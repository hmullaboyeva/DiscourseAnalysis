# -*- coding: utf-8 -*-

import os
import re
import pandas as pd
from collections import Counter

# ----------------------------
# STOP WORDS
# ----------------------------
STOP_WORDS = [
    "va", "bilan", "ham", "uchun", "bu", "shu", "o‘sha",
    "lekin", "ammo", "yoki", "hamda", "biroq",
    "da", "de", "dan", "ga", "ni", "ku"
]

# ----------------------------
# LUG‘ATLAR
# ----------------------------
PERSUASIVE = ["kerak", "zarur", "lozim", "shart", "muhim"]
EVALUATIVE = ["yaxshi", "yomon", "kuchli", "zaif", "foydali", "zararli"]
EMOTIONAL = ["afsuski", "ajoyib", "dahshatli", "quvonarli", "achinarli"]
ARGUMENTATIVE = ["chunki", "shuning uchun", "demak", "natijada"]

IDEOLOGY = ["jamiyat", "davlat", "xalq", "siyosat", "hukumat"]
INFLUENCE = ["ta’sir", "undamoq", "ishontirmoq", "rag‘bat"]

# ----------------------------
# TOKENIZER (’ saqlanadi)
# ----------------------------
def tokenize(text):
    return re.findall(r"[a-zA-Zʻ’‘']+", text.lower())

def remove_stopwords(words):
    return [w for w in words if w not in STOP_WORDS]

def ngrams(words, n=2):
    return zip(*[words[i:] for i in range(n)])

# ----------------------------
# ANALYZE
# ----------------------------
def analyze_text(text):
    raw = tokenize(text)
    words = remove_stopwords(raw)

    word_freq = Counter(words)

    bigrams = Counter([" ".join(bg) for bg in ngrams(words, 2)])
    trigrams = Counter([" ".join(tg) for tg in ngrams(words, 3)])

    return {
        "total_words": len(words),

        "persuasive": sum(1 for w in raw if w in PERSUASIVE),
        "evaluative": sum(1 for w in raw if w in EVALUATIVE),
        "emotional": sum(1 for w in raw if w in EMOTIONAL),
        "argumentative": sum(1 for w in raw if w in ARGUMENTATIVE),

        "ideology": sum(1 for w in raw if w in IDEOLOGY),
        "influence": sum(1 for w in raw if w in INFLUENCE),

        "top_words": word_freq.most_common(10),
        "bigrams": bigrams.most_common(10),
        "trigrams": trigrams.most_common(10)
    }

# ----------------------------
def load_corpus(folder):
    texts = []
    for file in sorted(os.listdir(folder)):
        if file.endswith(".txt"):
            with open(os.path.join(folder, file), encoding="utf-8") as f:
                texts.append((file, f.read()))
    return texts

# ----------------------------
def analyze_corpus(folder):
    corpus = load_corpus(folder)
    results = []

    for fname, text in corpus:
        res = analyze_text(text)

        results.append({
            "file": fname,
            "words": res["total_words"],

            "persuasive": res["persuasive"],
            "evaluative": res["evaluative"],
            "emotional": res["emotional"],
            "argumentative": res["argumentative"],

            "ideology": res["ideology"],
            "influence": res["influence"],

            "top_words": str(res["top_words"]),
            "bigrams": str(res["bigrams"]),
            "trigrams": str(res["trigrams"])
        })

    return pd.DataFrame(results)

# ----------------------------
# EXCEL + ALL PLOTS
# ----------------------------
def export_to_excel_with_plots(df, filename="diskurs_natija.xlsx"):
    with pd.ExcelWriter(filename, engine='xlsxwriter') as writer:
        workbook = writer.book

        # ============================
        # 1. MAIN TABLE
        # ============================
        df.to_excel(writer, sheet_name="Jadval", index=False)

        # ============================
        # 2. STRATEGIYALAR PLOT
        # ============================
        sheet = workbook.add_worksheet("Strategiyalar")

        cols = ["persuasive", "evaluative", "emotional", "argumentative"]
        sums = df[cols].sum()

        sheet.write_row("A1", ["Type", "Count"])
        for i, (k, v) in enumerate(sums.items()):
            sheet.write_row(i+1, 0, [k, v])

        chart = workbook.add_chart({'type': 'column'})
        chart.add_series({
            'categories': f"=Strategiyalar!A2:A{len(sums)+1}",
            'values':     f"=Strategiyalar!B2:B{len(sums)+1}",
        })
        chart.set_title({"name": "Nutq strategiyalari"})
        sheet.insert_chart("D2", chart)

        # ============================
        # 3. IDEOLOGY PLOT
        # ============================
        sheet = workbook.add_worksheet("Ideologiya")

        cols = ["ideology", "influence"]
        sums = df[cols].sum()

        sheet.write_row("A1", ["Type", "Count"])
        for i, (k, v) in enumerate(sums.items()):
            sheet.write_row(i+1, 0, [k, v])

        chart = workbook.add_chart({'type': 'column'})
        chart.add_series({
            'categories': f"=Ideologiya!A2:A{len(sums)+1}",
            'values':     f"=Ideologiya!B2:B{len(sums)+1}",
        })
        chart.set_title({"name": "Ideologik birliklar"})
        sheet.insert_chart("D2", chart)

        # ============================
        # 4. TOP WORDS PLOT
        # ============================
        all_words = Counter()
        for row in df["top_words"]:
            all_words.update(dict(eval(row)))

        top = all_words.most_common(10)

        sheet = workbook.add_worksheet("Top_words")
        sheet.write_row("A1", ["Word", "Count"])

        for i, (w, c) in enumerate(top):
            sheet.write_row(i+1, 0, [w, c])

        chart = workbook.add_chart({'type': 'column'})
        chart.add_series({
            'categories': f"=Top_words!A2:A{len(top)+1}",
            'values':     f"=Top_words!B2:B{len(top)+1}",
        })
        chart.set_title({"name": "Eng ko‘p so‘zlar"})
        sheet.insert_chart("D2", chart)

        # ============================
        # 5. BIGRAMS PLOT
        # ============================
        all_bigrams = Counter()
        for row in df["bigrams"]:
            all_bigrams.update(dict(eval(row)))

        top = all_bigrams.most_common(10)

        sheet = workbook.add_worksheet("Bigrams")
        sheet.write_row("A1", ["Bigram", "Count"])

        for i, (w, c) in enumerate(top):
            sheet.write_row(i+1, 0, [w, c])

        chart = workbook.add_chart({'type': 'column'})
        chart.add_series({
            'categories': f"=Bigrams!A2:A{len(top)+1}",
            'values':     f"=Bigrams!B2:B{len(top)+1}",
        })
        chart.set_title({"name": "Kollokatsiyalar"})
        sheet.insert_chart("D2", chart)

    print("✅ Excel + barcha grafiklar tayyor:", filename)

# ----------------------------
# MAIN
# ----------------------------
def main():
    folder = "text"

    df = analyze_corpus(folder)
    print(df)

    export_to_excel_with_plots(df)

    print("\n🚀 HAMMASI TUGADI")

# ----------------------------
if __name__ == "__main__":
    main()