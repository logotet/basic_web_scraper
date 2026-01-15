import csv

def write_csv_report(page_data, filename="report.csv"):
    rows = list(page_data)
    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(f=file, fieldnames=["page_url", "h1", "first_paragraph", "outgoing_link_urls", "image_urls"])
        writer.writeheader()
        for line in rows:
            print(f"line {line}")
            print()
            writer.writerow(line)
            ";".join(line["outgoing_link_urls"])
            ";".join(line["image_urls"])