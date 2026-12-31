# CloudMind phase3.py, inference only
import re,json,math
from pathlib import Path
def _murmur_hash3_32(text, seed=42):
    data = text.encode("utf-8")
    length = len(data)
    c1 = 0xcc9e2d51
    c2 = 0x1b873593
    h1 = seed
    rounded_end = (length // 4) * 4
    for index in range(0, rounded_end, 4):
        word = int.from_bytes(data[index:index + 4], "little")
        word = (word * c1) & 0xffffffff
        word = ((word << 15) | (word >> 17)) & 0xffffffff
        word = (word * c2) & 0xffffffff
        h1 ^= word
        h1 = ((h1 << 13) | (h1 >> 19)) & 0xffffffff
        h1 = (h1 * 5 + 0xe6546b64) & 0xffffffff
    tail = data[rounded_end:]
    word = 0
    if len(tail) == 3:
        word ^= tail[2] << 16
    if len(tail) >= 2:
        word ^= tail[1] << 8
    if len(tail) >= 1:
        word ^= tail[0]
        word = (word * c1) & 0xffffffff
        word = ((word << 15) | (word >> 17)) & 0xffffffff
        word = (word * c2) & 0xffffffff
        h1 ^= word
    h1 ^= length
    h1 ^= h1 >> 16
    h1 = (h1 * 0x85ebca6b) & 0xffffffff
    h1 ^= h1 >> 13
    h1 = (h1 * 0xc2b2ae35) & 0xffffffff
    h1 ^= h1 >> 16
    return h1


class SavedTextClassifier:
    def __init__(self, state):
        self.state = state
        self.labels = state["labels"]
        self.num_features = state["num_features"]
        self.idf = state["idf"]
        self.classifier = state["classifier"]
        self.stop_words = set(state["stop_words"])

    @classmethod
    def from_pipeline(cls, fitted, classifier_name):
        indexer = fitted.stages[4]
        idf_model = fitted.stages[3]
        classifier = fitted.stages[5]
        labels = list(indexer.labels)
        idf_vector = idf_model.idf.toArray().tolist()
        state = {
            "classifier_name": classifier_name,
            "labels": labels,
            "num_features": len(idf_vector),
            "idf": idf_vector,
            "stop_words": StopWordsRemover.loadDefaultStopWords("english"),
        }
        if classifier_name == "logistic_regression":
            if hasattr(classifier, "coefficientMatrix"):
                matrix = classifier.coefficientMatrix.toArray()
                intercept = (
                    classifier.interceptVector.toArray().tolist()
                    if hasattr(classifier, "interceptVector")
                    else [classifier.intercept] * len(labels)
                )
            else:
                matrix = [classifier.coefficients.toArray().tolist()]
                intercept = [classifier.intercept]
            state["classifier"] = {
                "coefficients": matrix.tolist() if hasattr(matrix, "tolist") else matrix,
                "intercepts": intercept,
            }
        else:
            state["classifier"] = {
                "pi": classifier.pi.toArray().tolist(),
                "theta": classifier.theta.toArray().tolist(),
            }
        return cls(state)

    def predict(self, text):
        tokens = [
            token
            for token in re.split(r"\W+", text.lower(), flags=re.ASCII)
            if len(token) >= 2 and token not in self.stop_words
        ]
        features = {}
        for token in tokens:
            index = _murmur_hash3_32(token) % self.num_features
            features[index] = features.get(index, 0.0) + 1.0
        vector = {
            index: count * (self.idf[index] if index < len(self.idf) else 1.0)
            for index, count in features.items()
        }

        if self.state["classifier_name"] == "logistic_regression":
            coefficients = self.classifier["coefficients"]
            intercepts = self.classifier["intercepts"]
            logits = []
            for class_index in range(len(coefficients)):
                logits.append(
                    intercepts[class_index]
                    + sum(
                        weight * vector.get(index, 0.0)
                        for index, weight in enumerate(coefficients[class_index])
                    )
                )
            if len(logits) == 1:
                logits = [-logits[0], logits[0]]
        else:
            theta = self.classifier["theta"]
            pi = self.classifier["pi"]
            logits = [
                pi[class_index]
                + sum(
                    theta[class_index][index] * count
                    for index, count in vector.items()
                    if index < len(theta[class_index])
                )
                for class_index in range(len(pi))
            ]
        maximum = max(logits)
        exp_logits = [math.exp(value - maximum) for value in logits]
        denominator = sum(exp_logits)
        probabilities = [value / denominator for value in exp_logits]
        if len(probabilities) != len(self.labels):
            probabilities = probabilities[-len(self.labels):]
        predicted_index = max(range(len(probabilities)), key=probabilities.__getitem__)
        return {
            "predicted_sentiment": self.labels[predicted_index],
            "probabilities": {
                name: float(probability)
                for name, probability in zip(self.labels, probabilities)
            },
        }

    def save(self, path):
        path = Path(path)
        path.mkdir(parents=True, exist_ok=True)
        (path / "text_classifier_state.json").write_text(
            json.dumps(self.state, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

    @classmethod
    def load(cls, path):
        path = Path(path)
        state = json.loads(
            (path / "text_classifier_state.json").read_text(encoding="utf-8")
        )
        return cls(state)


