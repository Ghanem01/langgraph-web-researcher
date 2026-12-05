import json  # Permet de lire les questions et d'enregistrer les résultats.
import os  # Permet de masquer la clé API si une erreur la mentionne.
import time  # Permet de mesurer la durée de chaque essai.
from pathlib import Path  # Permet de localiser les fichiers du benchmark.
from openai import APIError  # Identifie les erreurs renvoyées par l'API du modèle.
from langchain_core.messages import AIMessage, ToolMessage  # Permet d'inspecter les réponses et résultats d'outils.

from main import run_agent  # Importe le graphe sans démarrer le chat interactif.


REPETITIONS = 1  # Commence par un essai par question et par mode de recherche.
SEARCH_MODES = (False, True)  # Compare le même modèle sans recherche puis avec recherche.
QUESTIONS_PATH = Path(__file__).with_name("questions.json")  # Pointe vers les questions de ce dossier.
RESULTS_PATH = Path(__file__).with_name("results.json")  # Enregistre les essais dans ce dossier.


def save_results(records: list[dict]) -> None:  # Enregistre les résultats déjà obtenus.
    RESULTS_PATH.write_text(  # Écrit le rapport sur le disque.
        json.dumps(records, indent=2, ensure_ascii=False),  # Formate le rapport en JSON lisible.
        encoding="utf-8",  # Préserve correctement les caractères accentués.
    )


def main() -> None:  # Définit le déroulement du benchmark.
    questions = json.loads(QUESTIONS_PATH.read_text(encoding="utf-8"))  # Charge le jeu de questions figé.
    records: list[dict] = []  # Prépare la liste des essais de cette exécution.

    for item in questions:  # Parcourt chaque question du jeu.
        for search_enabled in SEARCH_MODES:  # Teste les deux conditions de recherche.
            for repetition in range(1, REPETITIONS + 1):  # Répète chaque condition le nombre de fois choisi.
                started_at = time.perf_counter()  # Démarre le chronomètre de cet essai.

                try:  # Permet de sauvegarder les essais précédents si l'API échoue.
                    result = run_agent(item["question"], tool_mode="web" if search_enabled else "none")  # Lance une question sans historique.
                except APIError as error:  # Enregistre les erreurs d'appel au modèle sans les cacher.
                    api_key = os.getenv("OPENROUTER_API_KEY", "")  # Récupère la clé uniquement pour la masquer dans le texte d'erreur.
                    error_message = str(error).replace(api_key, "[REDACTED]") if api_key else str(error)  # Empêche d'écrire la clé dans le rapport.
                    records.append({  # Ajoute un enregistrement pour cet essai échoué.
                        "question_id": item["id"],  # Identifie la question.
                        "category": item["category"],  # Garde sa catégorie.
                        "search_enabled": search_enabled,  # Indique si l'outil était disponible.
                        "repetition": repetition,  # Indique le numéro de répétition.
                        "latency_seconds": round(time.perf_counter() - started_at, 3),  # Enregistre le temps avant l'erreur.
                        "status": "api_error",  # Distingue l'erreur d'une réponse normale.
                        "error_type": type(error).__name__,  # Enregistre la classe d'erreur.
                        "error_message": error_message,  # Enregistre le message d'erreur avec la clé masquée.
                    })
                    save_results(records)  # Préserve les essais précédents et cette erreur.
                    raise  # Réaffiche l'erreur afin qu'elle ne soit pas silencieuse.

                messages = result["messages"]  # Récupère les messages produits par le graphe.
                tool_results = [message for message in messages if isinstance(message, ToolMessage)]  # Sélectionne les résultats d'outils.
                search_calls = sum(message.name == "web_search" for message in tool_results)  # Compte les recherches exécutées.
                search_errors = sum(  # Compte les échecs signalés par l'outil de recherche.
                    isinstance(message.content, str) and message.content.startswith("SEARCH_ERROR:")  # Repère le marqueur d'échec.
                    for message in tool_results  # Vérifie chaque résultat d'outil.
                )
                final_answer = next(  # Cherche la dernière réponse finale du modèle.
                    (message for message in reversed(messages) if isinstance(message, AIMessage) and not message.tool_calls),  # Ignore les messages qui ne font que demander un outil.
                    None,  # Utilise None si le graphe n'a pas produit de réponse finale.
                )
                answer_text = str(final_answer.content) if final_answer else ""  # Convertit la réponse en texte enregistrable.
                status = "search_error" if search_errors else "ok" if final_answer else "no_final_answer"  # Qualifie le résultat de l'essai.

                records.append({  # Ajoute les mesures de cet essai.
                    "question_id": item["id"],  # Identifie la question.
                    "category": item["category"],  # Garde sa catégorie.
                    "question": item["question"],  # Enregistre la question utilisée.
                    "search_enabled": search_enabled,  # Indique la condition testée.
                    "repetition": repetition,  # Indique le numéro de répétition.
                    "answer": answer_text,  # Enregistre la réponse brute pour une notation manuelle ultérieure.
                    "search_calls": search_calls,  # Enregistre le nombre de recherches exécutées.
                    "search_errors": search_errors,  # Enregistre le nombre d'erreurs de recherche.
                    "latency_seconds": round(time.perf_counter() - started_at, 3),  # Mesure la durée totale de cet essai.
                    "status": status,  # Indique si l'essai a réussi ou rencontré un problème.
                    "human_label": None,  # Réserve le champ à notre notation correcte/incorrecte/refus justifié.
                })
                save_results(records)  # Sauvegarde après chaque essai pour préserver la progression.
                print(f"{item['id']} | search={search_enabled} | {status} | {records[-1]['latency_seconds']}s")  # Affiche un résumé sans dérouler toute la réponse.

    print(f"Saved {len(records)} trials to {RESULTS_PATH}")  # Confirme le nombre d'essais et le fichier de sortie.


if __name__ == "__main__":  # Lance le benchmark uniquement si ce fichier est exécuté directement.
    main()  # Démarre les essais.