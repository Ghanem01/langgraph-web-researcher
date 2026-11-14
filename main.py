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

class AgentState(TypedDict):  # Describes the shared data that moves between graph steps.
    messages: Annotated[list[AnyMessage], add_messages]  # Stores conversation messages and appends new ones.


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

def answer_question(state: AgentState) -> dict[str, list[AIMessage]]:  # Calls the model using the current graph messages.
    model_with_tools = model.bind_tools([web_search])  # Makes the web-search tool available to the model.
    response = model_with_tools.invoke(  # Sends the instruction and conversation to the model.
        [
            SystemMessage(  # Tells the model when to search and how to handle private facts.
                content=(
                    "Be helpful and accurate. "
                    "Use web_search for current facts, such as today's sports scores. "
                    "If you are unsure, say so instead of inventing an answer. "
                    "Do not use web search to guess private facts about the user."
                )
            ),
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
    search_failed = any(  # Checks whether one of those tool results reports a search failure.
        isinstance(message, ToolMessage)  # Only tool-result messages can report a search result.
        and message.tool_call_id in tool_call_ids  # Ignores results belonging to earlier turns.
        and isinstance(message.content, str)  # Confirms the result is text.
        and message.content.startswith("SEARCH_ERROR:")  # Detects the failure marker.
        for message in state["messages"]  # Checks the conversation messages.
    )
    if search_failed:  # Avoids asking the model to guess after search failed.
        return END  # Ends this graph turn.
    return "answer_question"  # Sends successful search results back to the model.

workflow = StateGraph(AgentState)  # Creates a graph that shares the messages state.
workflow.add_node("answer_question", answer_question)  # Adds the model-calling step.
workflow.add_node("tools", ToolNode([web_search]))  # Adds a step that can execute web_search.
workflow.add_edge(START, "answer_question")  # Starts by asking the model what to do.
workflow.add_conditional_edges("answer_question", route_after_answer)  # Searches if requested; otherwise ends.
workflow.add_conditional_edges("tools", route_after_search)  # Ends on search failure; otherwise returns to the model.
app = workflow.compile()  # Compiles the workflow so it can run.

history: list[AnyMessage] = []  # Keeps conversation messages while this program is running.

while True:  # Repeats so you can ask multiple questions.
    try:  # Handles Ctrl+C or end-of-input cleanly.
        question = input("You (type 'exit' to quit): ").strip()  # Reads and trims your question.
    except (EOFError, KeyboardInterrupt):  # Detects when you ask the program to stop.
        print("\nGoodbye!")  # Prints a friendly exit message.
        break  # Leaves the conversation loop.

    if question.lower() in {"exit", "quit"}:  # Checks whether you typed an exit command.
        print("Goodbye!")  # Prints a friendly exit message.
        break  # Leaves the conversation loop.

    if not question:  # Skips empty input.
        continue  # Returns to the prompt.

    previous_message_count = len(history)  # Remembers where this turn's new messages will begin.
    result = app.invoke({"messages": [*history, HumanMessage(content=question)]})  # Runs the graph with history and the new question.
    history = result["messages"]  # Saves the updated conversation, including any tool calls and results.
    turn_messages = history[previous_message_count:]  # Selects only messages from this turn for display.

    for message in turn_messages:  # Shows this turn's search activity, if any.
        if isinstance(message, AIMessage) and message.tool_calls:  # Finds a tool request made by the model.
            for tool_call in message.tool_calls:  # Handles each requested tool call.
                print(f"\nSearch query: {tool_call['args'].get('query')}")  # Displays the query sent to web search.
        elif isinstance(message, ToolMessage):  # Finds a result returned by a tool.
            print(f"\nSearch results used by agent:\n{message.content}")  # Displays the search result text.

    last_message = turn_messages[-1]  # Gets the final message from this turn.
    if isinstance(last_message, ToolMessage) and isinstance(last_message.content, str) and last_message.content.startswith("SEARCH_ERROR:"):  # Checks whether this turn's search failed.
        print("\nAgent > Web search failed, so I can't verify current information. Please try again later.")  # Gives a clear failure response.
    else:  # Handles a normal answer.
        print(f"\nAgent > {last_message.content}")  # Displays the assistant's reply.