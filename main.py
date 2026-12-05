import os  # Lets Python read your API key from the environment.
from typing import Annotated, TypedDict  # Lets us describe the data that travels through the graph.

from ddgs import DDGS # Provides the web-search client.
from ddgs.exceptions import DDGSException  # Lets us catch the search library's specific errors.
from langchain_core.tools import tool # Marks a Python function as a tool the model can use.

from dotenv import load_dotenv  # Loads settings from your local .env file.
from langchain_core.messages import AIMessage, AnyMessage, HumanMessage, SystemMessage, ToolMessage  # ToolMessage represents a tool's result.from langgraph.graph.message import add_messages  # Tells LangGraph how to add new messages to the state.
from langgraph.prebuilt import ToolNode  # Adds a graph node that executes requested tools.
from langchain_openai import ChatOpenAI  # Connects LangChain to OpenRouter's compatible API.
from langgraph.graph import END, START, StateGraph  # Provides the building blocks for a workflow graph.
from langgraph.graph.message import add_messages  # Tells LangGraph to append new messages to the message history.

from news_store import NewsStore  # Gives the agent read access to the local AI-news archive.


class AgentState(TypedDict):  # Describes the shared data that moves between graph steps.
    messages: Annotated[list[AnyMessage], add_messages]  # Stores conversation messages and appends new ones.
    tool_mode: str  # Names which tools the model may use this turn (see TOOL_MODES).


load_dotenv()  # Loads values from .env into the environment.

api_key = os.getenv("OPENROUTER_API_KEY")  # Reads the key without putting it in the code.
if not api_key:  # Checks that the key was loaded.
    raise SystemExit("OPENROUTER_API_KEY is missing from .env")  # Stops with a clear message if it is missing.


model = ChatOpenAI(  # Creates the chat model that our graph step will call.
    model="nvidia/nemotron-3-ultra-550b-a55b:free",  # Selects the free model you tested.
    base_url="https://openrouter.ai/api/v1",  # Sends requests to OpenRouter.
    api_key=api_key,  # Supplies the key loaded from .env.
)


@tool  # Makes this function available as a tool the model can request.
def web_search(query: str) -> str:  # Accepts a search query and returns text.
    """Search the web and return a few result titles, URLs, and snippets."""  # Describes the tool to the model.
    try:  # Starts a block where we handle expected search-provider errors.
        with DDGS() as search_client:  # Opens the search client and closes it when finished.
            results = search_client.text(query, max_results=5)  # Requests up to five web results.
    except DDGSException:  # Handles a search-library failure without hiding unrelated programming errors.
        return "SEARCH_ERROR: Web search is temporarily unavailable. Do not guess current facts; tell the user the search failed."  # Marks failure distinctly from an empty result list.

    if not results:  # Checks whether search succeeded but found nothing.
        return "No search results were found."  # Reports no results, which is different from a failed search.

    return "\n\n".join(  # Combines the results into one response for the model.
        f"Title: {result.get('title', 'Untitled')}\n"  # Includes the page title when available.
        f"URL: {result.get('href', 'No URL')}\n"  # Includes the result URL when available.
        f"Snippet: {result.get('body', 'No snippet')}"  # Includes the result summary when available.
        for result in results  # Formats each result returned by the search.
    )

archive = NewsStore()  # Opens the SQLite archive filled by news_collector.py and arxiv_backfill.py.


@tool  # Makes this function available as a tool the model can request.
def search_archive(query: str) -> str:  # Accepts keywords and returns matching archived stories.
    """Search the local archive of recent AI news and arXiv papers (agents, LLMs, research). Use short keyword queries."""  # Describes the tool to the model.
    try:  # Handles database problems the same way as a failed web search.
        stories = archive.search_stories(query, limit=5)  # Runs a ranked full-text search (FTS5 + BM25).
    except Exception as error:  # Reports any database failure instead of crashing the graph.
        return f"SEARCH_ERROR: Archive search failed ({type(error).__name__}). Do not guess; say the archive was unavailable."

    if not stories:  # Checks whether the archive has nothing on this topic.
        return "No archived stories matched this query."  # Lets the model try other keywords or another tool.

    return "\n\n".join(  # Combines the stories into one response for the model.
        f"Title: {story['title']}\n"  # Includes the story title.
        f"Date: {story['published_at'][:10]}\n"  # Includes the publication date.
        f"Source: {', '.join(story['sources'])}\n"  # Includes the feed the story came from.
        f"URL: {story['link']}\n"  # Includes the link the model must cite.
        f"Summary: {story['summary'][:500]}"  # Includes a shortened summary to keep the context small.
        for story in stories  # Formats each matching story.
    )


TOOL_MODES = {  # Each mode is one experimental condition: which tools the model is allowed to call.
    "none": [],  # The model answers from its own knowledge only.
    "web": [web_search],  # The model can search the web.
    "archive": [search_archive],  # The model can search the curated archive only.
    "web_archive": [web_search, search_archive],  # The model can use both and choose.
}

SYSTEM_PROMPT = (  # Shared instructions for every mode, so only the available tools differ between conditions.
    "Be helpful and accurate. "
    "If tools are available, use them for recent facts instead of relying on memory. "
    "search_archive covers recent AI news and arXiv papers; web_search covers the general web. "
    "Cite the URL of every source you rely on. "
    "If you are unsure or found nothing, say so instead of inventing an answer. "
    "Do not use search to guess private facts about the user."
)


def answer_question(state: AgentState) -> dict[str, list[AIMessage]]:  # Calls the model using the current graph messages.
    tools = TOOL_MODES[state["tool_mode"]]  # Selects the tools allowed in this condition.
    model_with_tools = model.bind_tools(tools) if tools else model  # Binds tools only when the mode allows some.
    response = model_with_tools.invoke(  # Sends the instruction and conversation to the model.
        [
            SystemMessage(content=SYSTEM_PROMPT),  # Tells the model when to search and how to cite.
            *state["messages"],  # Adds the user's question and any tool results to the request.
        ]
    )
    return {"messages": [response]}  # Adds the model's answer or tool request to the graph state.


def route_after_answer(state: AgentState) -> str:  # Chooses the next graph step based on the model response.
    last_message = state["messages"][-1]  # Gets the newest message in the graph state.
    if isinstance(last_message, AIMessage) and last_message.tool_calls:  # Checks whether the model requested a tool.
        return "tools"  # Routes to the node that runs web_search.
    return END  # Finishes when the model has answered without requesting a tool.


def route_after_search(state: AgentState) -> str:  # Chooses the next step after a search.
    latest_tool_request = next(  # Finds the most recent request the model made to a tool.
        (message for message in reversed(state["messages"]) if isinstance(message, AIMessage) and message.tool_calls),  # Searches messages from newest to oldest.
        None,  # Uses None if no tool request exists.
    )
    tool_call_ids = {call["id"] for call in latest_tool_request.tool_calls} if latest_tool_request else set()  # Gets IDs for this search request only.
    latest_results = [  # Collects the results of this tool request only.
        message for message in state["messages"]  # Checks the conversation messages.
        if isinstance(message, ToolMessage) and message.tool_call_id in tool_call_ids  # Ignores results belonging to earlier turns.
    ]
    all_failed = bool(latest_results) and all(  # True only if every tool in this request failed.
        isinstance(message.content, str) and message.content.startswith("SEARCH_ERROR:")  # Detects the failure marker.
        for message in latest_results
    )
    if all_failed:  # Avoids asking the model to guess when it has no evidence at all.
        return END  # Ends this graph turn.
    return "answer_question"  # Sends successful search results back to the model.

workflow = StateGraph(AgentState)  # Creates a graph that shares the messages state.
workflow.add_node("answer_question", answer_question)  # Adds the model-calling step.
workflow.add_node("tools", ToolNode([web_search, search_archive]))  # Adds a step that can execute any tool the model requests.
workflow.add_edge(START, "answer_question")  # Starts by asking the model what to do.
workflow.add_conditional_edges("answer_question", route_after_answer)  # Searches if requested; otherwise ends.
workflow.add_conditional_edges("tools", route_after_search)  # Ends on search failure; otherwise returns to the model.
app = workflow.compile()  # Compiles the workflow so it can run.

def run_agent(  # Crée une fonction que le chat et l'évaluateur pourront réutiliser.
    question: str,  # Reçoit la question à poser à l'agent.
    tool_mode: str = "web_archive",  # Choisit les outils autorisés : none, web, archive ou web_archive.
    history: list[AnyMessage] | None = None,  # Permet au chat de fournir son historique, ou de démarrer sans historique.
) -> dict[str, list[AnyMessage]]:  # Renvoie l'état final produit par le graphe.
    if tool_mode not in TOOL_MODES:  # Refuse un mode inconnu plutôt que de l'ignorer silencieusement.
        raise ValueError(f"Unknown tool_mode {tool_mode!r}; expected one of {sorted(TOOL_MODES)}")
    messages = [*(history or []), HumanMessage(content=question)]  # Prépare l'historique et ajoute la nouvelle question.
    return app.invoke(  # Exécute le graphe avec les paramètres reçus.
        {
            "messages": messages,  # Fournit les messages au graphe.
            "tool_mode": tool_mode,  # Indique les outils autorisés pour cet appel.
        }
    )

def main() -> None:  # Defines the interactive command-line program.
    history: list[AnyMessage] = []  # Keeps conversation messages while this run is active.

    while True:  # Repeats so you can ask multiple questions.
        try:  # Handles Ctrl+C or end-of-input cleanly.
            question = input("You (type 'exit' to quit): ").strip()  # Reads your question.
        except (EOFError, KeyboardInterrupt):  # Detects when you ask the program to stop.
            print("\nGoodbye!")  # Prints an exit message.
            break  # Leaves the conversation loop.

        if question.lower() in {"exit", "quit"}:  # Checks for an exit command.
            print("Goodbye!")  # Prints an exit message.
            break  # Leaves the conversation loop.

        if not question:  # Checks whether the input is empty.
            continue  # Prompts for another question.

        previous_message_count = len(history)  # Marks where this turn's messages begin.
        result = run_agent(question, tool_mode="web_archive", history=history)  # Appelle l'agent avec le web et l'archive, et l'historique du chat.
        history = result["messages"]  # Keeps the updated conversation for the next turn.
        turn_messages = history[previous_message_count:]  # Selects messages produced in this turn.

        for message in turn_messages:  # Displays this turn's search activity, if any.
            if isinstance(message, AIMessage) and message.tool_calls:  # Finds a tool request from the model.
                for tool_call in message.tool_calls:  # Handles each requested tool call.
                    print(f"\n{tool_call['name']} query: {tool_call['args'].get('query')}")  # Displays which tool was used and its query.
            elif isinstance(message, ToolMessage):  # Finds a result returned by the search tool.
                print(f"\nSearch results used by agent:\n{message.content}")  # Displays the search results.

        last_message = turn_messages[-1]  # Gets the final message from this turn.
        if isinstance(last_message, ToolMessage) and isinstance(last_message.content, str) and last_message.content.startswith("SEARCH_ERROR:"):  # Detects a failed search.
            print("\nAgent > Web search failed, so I can't verify current information. Please try again later.")  # Avoids presenting an unverified answer.
        else:  # Handles a normal answer.
            print(f"\nAgent > {last_message.content}")  # Displays the assistant's reply.


if __name__ == "__main__":  # Runs the chat only when main.py is executed directly.
    main()  # Starts the interactive program.