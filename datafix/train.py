import requests
import csv

API_URL = "https://wger.de/api/v2/exerciseinfo/?language=2&limit=1000"
headers = {"Accept": "application/json"}

response = requests.get(API_URL, headers=headers)
data = response.json()["results"]

# 提取你关心的字段
with open("wger_workouts.csv", mode="w", newline='', encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(["id", "name", "description", "category", "equipment", "muscles", "muscles_secondary"])

    for exercise in data:
        name = ""
        description = ""
        translations = exercise.get("translations", [])
        for t in translations:
            if t["language"] == 2:  # English
                name = t["name"]
                description = t["description"]
                break

        writer.writerow([
            exercise["id"],
            name,
            description,
            exercise["category"]["name"] if exercise["category"] else "",
            ", ".join(e["name"] for e in exercise.get("equipment", [])),
            ", ".join(m["name"] for m in exercise.get("muscles", [])),
            ", ".join(m["name"] for m in exercise.get("muscles_secondary", [])),
        ])
