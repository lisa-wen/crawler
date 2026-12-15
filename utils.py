from typing import Any
import requests
from bs4 import BeautifulSoup
from collections import deque
from urllib.parse import urljoin
import warnings

warnings.simplefilter("ignore")


def search(start_urls, max_depth, query, is_dfs):
    """
    Führt Crawling auf Webseiten durch und gibt eine Liste von besuchten Seiten und ihrer Tiefe zurück.
    :param query: Anfragetext
    :param start_urls: Liste von Start-URLs
    :param max_depth: Maximale Tiefe, bis zu der gecrawlt werden soll
    :param is_dfs: Boolean-Wert, der anzeigt, ob es sich um eine Tiefensuche handelt. Falls nicht, erfolgt Breitensuche
    :return: Liste von Webseiten und ihrer Tiefe
    """
    # Warteschlange initialisieren (enthält Paare: URL und Tiefe)
    structure = deque([(url, 0) for url in start_urls])
    # Gesehene URLs speichern
    seen = set()
    for url in start_urls:
        seen.add(url)
    # Ergebnisliste
    crawled_pages: list[tuple[Any, int]] = []
    # Solange noch Elemente in der Datenstruktur vorhanden sind
    while structure:
        current_url, depth = structure.pop() if is_dfs else structure.popleft()
        # Webseiteninhalt holen und Links extrahieren
        try:
            if is_dfs:
                print("Tiefensuche "+current_url)
            else:
                print("Breitensuche " + current_url)
            response = requests.get(current_url, timeout=5)
            response.raise_for_status()
            # Wortabgleich mit dem Seiteninhalt durchführen. Falls Wort (query) enthalten, extrahiere alle Links
            if query.lower() in response.text.lower():
                soup = BeautifulSoup(response.text, "html.parser")
                # Alle Links auf der Seite finden
                crawled_pages.append((current_url, depth))
                if depth < max_depth:
                    for link in soup.find_all("a", href=True):
                        full_url = urljoin(current_url, link["href"]).split("#")[0]
                        # Falls die Seite noch nicht besucht wurde, füge sie zur Datenstruktur hinzu
                        if full_url.startswith("http") and full_url not in seen:
                            structure.append((full_url, depth + 1))
                            seen.add(full_url)

        except Exception as e:
            # Fehlerhafte URLs ignorieren
            print(f"Fehler beim Abrufen von {current_url}: {e}")

    # Ergebnis zurückgeben, wenn keine weiteren Knoten existieren
    return crawled_pages


def write_file(file_name, results):
    with open(file_name, "w", encoding="utf-8") as file:
        for url, depth in results:
            file.write(f"Tiefe {depth}: {url}\n")
