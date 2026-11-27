import numpy as np

import event_data

FEATURES = (
    "Shots", "Shots on target", "Possession %", "Pass accuracy %",
    "Opponent shots", "Opponent shots on target",
)
CLASSES = ("W", "D", "L")
K_VALUES = tuple(range(1, 26, 2))


class Dataset:
    def __init__(self, X, y, groups, labels):
        self.X = X
        self.y = y
        self.groups = groups
        self.labels = labels


def team_features(own, opp):
    total_passes = own["passes"] + opp["passes"]
    possession = 100 * own["passes"] / total_passes if total_passes else 50.0
    accuracy = 100 * own["passes_ok"] / own["passes"] if own["passes"] else 0.0
    return [own["shots"], own["on_target"], possession, accuracy,
            opp["shots"], opp["on_target"]]


def result_letter(scored, conceded):
    if scored > conceded:
        return "W"
    if scored < conceded:
        return "L"
    return "D"


def load_dataset(path=event_data.EVENTS_FILE):
    X, y, groups, labels = [], [], [], []
    for number, m in enumerate(event_data.read_event_matches(path)):
        sides = (
            (m["home"], m["away"], m["home_goals"], m["away_goals"],
             m["home_stats"], m["away_stats"]),
            (m["away"], m["home"], m["away_goals"], m["home_goals"],
             m["away_stats"], m["home_stats"]),
        )
        for club, rival, scored, conceded, own, opp in sides:
            X.append(team_features(own, opp))
            y.append(result_letter(scored, conceded))
            groups.append(number)
            labels.append(f"{club} {scored}-{conceded} {rival}")
    return Dataset(np.array(X, dtype=float), np.array(y), np.array(groups),
                   labels)


def scale(train_X, X):
    mean = train_X.mean(axis=0)
    std = train_X.std(axis=0)
    std[std == 0] = 1.0
    return (train_X - mean) / std, (X - mean) / std


def nearest(train_X, X, k):
    train_scaled, scaled = scale(train_X, X)
    diff = scaled[:, None, :] - train_scaled[None, :, :]
    distances = np.sqrt((diff ** 2).sum(axis=2))
    order = np.argsort(distances, axis=1, kind="stable")[:, :k]
    return order, np.take_along_axis(distances, order, axis=1)


def vote(neighbour_labels):
    values, counts = np.unique(neighbour_labels, return_counts=True)
    tied = set(values[counts == counts.max()])
    for label in neighbour_labels:
        if label in tied:
            return label
    return neighbour_labels[0]


def predict(train_X, train_y, X, k):
    order, _ = nearest(train_X, X, k)
    return np.array([vote(train_y[row]) for row in order])


def cross_validate(data, k):
    predictions = np.empty_like(data.y)
    for group in np.unique(data.groups):
        test = data.groups == group
        predictions[test] = predict(data.X[~test], data.y[~test],
                                    data.X[test], k)
    return predictions


def accuracy(y, predictions):
    return float(np.mean(y == predictions))


def accuracy_by_k(data, k_values=K_VALUES):
    return [(k, accuracy(data.y, cross_validate(data, k))) for k in k_values]


def baseline_accuracy(y):
    _, counts = np.unique(y, return_counts=True)
    return float(counts.max() / counts.sum())


def confusion_matrix(y, predictions, classes=CLASSES):
    index = {c: i for i, c in enumerate(classes)}
    matrix = np.zeros((len(classes), len(classes)), dtype=int)
    for actual, predicted in zip(y, predictions):
        matrix[index[actual], index[predicted]] += 1
    return matrix
