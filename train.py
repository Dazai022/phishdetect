import csv
import os
import joblib
from typing import List
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report


def simple_features(text: str) -> List[float]:
  t = text.lower()
  return [
    float("http://" in t),
    float("https://" in t),
    float("@" in t),
    float(".zip" in t or ".exe" in t or ".scr" in t),
    float(any(k in t for k in ["urgent", "verify", "suspended", "confirm", "prize", "winner"])),
    float(any(tld in t for tld in [".tk", ".ml", ".ga", ".cf", ".gq"])),
    float(sum(c.isdigit() for c in t) > 5),
    float("paypal" in t or "apple" in t or "amazon" in t or "microsoft" in t or "google" in t or "facebook" in t),
  ]


def load_dataset(path: str):
  texts: List[str] = []
  labels: List[int] = []
  with open(path, newline='', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
      texts.append(row['text'])
      labels.append(int(row['label']))
  return texts, labels


def main():
  data_path = os.getenv('DATA_PATH', os.path.join(os.path.dirname(__file__), 'dataset.csv'))
  model_path = os.getenv('MODEL_PATH', os.path.join(os.path.dirname(__file__), 'model.joblib'))

  if not os.path.exists(data_path):
    # Create a tiny demo dataset if none exists
    with open(data_path, 'w', newline='', encoding='utf-8') as f:
      writer = csv.writer(f)
      writer.writerow(['text', 'label'])
      writer.writerow(['Your account is suspended, verify now http://phish.tk/login', 1])
      writer.writerow(['Congratulations, you are a winner! Download your prize.exe', 1])
      writer.writerow(['Weekly newsletter: our new blog post is live at https://example.com', 0])
      writer.writerow(['Your receipt for the recent purchase at example.com', 0])

  texts, labels = load_dataset(data_path)
  X = [simple_features(t) for t in texts]
  X_train, X_test, y_train, y_test = train_test_split(X, labels, test_size=0.2, random_state=42)

  clf = LogisticRegression(max_iter=1000)
  clf.fit(X_train, y_train)

  y_pred = clf.predict(X_test)
  print(classification_report(y_test, y_pred))

  os.makedirs(os.path.dirname(model_path), exist_ok=True)
  joblib.dump(clf, model_path)
  print(f"Saved model to {model_path}")


if __name__ == '__main__':
  main()


