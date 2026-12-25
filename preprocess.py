import pandas as pd
import re

df = pd.read_csv(
    "dataset/fake_job_postings.csv"
)

# Fill missing text values
text_columns = [
    "title",
    "company_profile",
    "description",
    "requirements",
    "benefits"
]

for col in text_columns:
    df[col] = df[col].fillna("")

# Combine important text columns
df["combined_text"] = (
    df["title"] + " " +
    df["company_profile"] + " " +
    df["description"] + " " +
    df["requirements"] + " " +
    df["benefits"]
)

# Clean text
def clean_text(text):
    text = text.lower()
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

df["combined_text"] = (
    df["combined_text"].apply(clean_text)
)

df = df.drop_duplicates()

df.to_csv(
    "dataset/cleaned_jobs.csv",
    index=False
)

print("Data preprocessing completed!")