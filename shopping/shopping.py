import csv
import sys

from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier

TEST_SIZE = 0.4


def main():

    # Check command-line arguments
    if len(sys.argv) != 2:
        sys.exit("Usage: python shopping.py data")

    # Load data from spreadsheet and split into train and test sets
    evidence, labels = load_data(sys.argv[1])
    X_train, X_test, y_train, y_test = train_test_split(
        evidence, labels, test_size=TEST_SIZE
    )

    # Train model and make predictions
    model = train_model(X_train, y_train)
    predictions = model.predict(X_test)
    sensitivity, specificity = evaluate(y_test, predictions)

    # Print results
    print(f"Correct: {(y_test == predictions).sum()}")
    print(f"Incorrect: {(y_test != predictions).sum()}")
    print(f"True Positive Rate: {100 * sensitivity:.2f}%")
    print(f"True Negative Rate: {100 * specificity:.2f}%")


def load_data(filename):
    """
    Load shopping data from a CSV file `filename` and convert into a list of
    evidence lists and a list of labels. Return a tuple (evidence, labels).
    """

    # Map month abbreviations to 0-indexed integers (Jan=0, Feb=1, ..., Dec=11)
    months = {
        "Jan": 0, "Feb": 1, "Mar": 2, "Apr": 3,
        "May": 4, "June": 5, "Jul": 6, "Aug": 7,
        "Sep": 8, "Oct": 9, "Nov": 10, "Dec": 11
    }

    evidence = []
    labels = []

    with open(filename) as f:
        reader = csv.DictReader(f)

        for row in reader:
            # Build one evidence list per row, casting each column
            # to the exact type the spec requires
            evidence.append([
                int(row["Administrative"]),               # int
                float(row["Administrative_Duration"]),    # float
                int(row["Informational"]),                # int
                float(row["Informational_Duration"]),     # float
                int(row["ProductRelated"]),               # int
                float(row["ProductRelated_Duration"]),    # float
                float(row["BounceRates"]),                # float
                float(row["ExitRates"]),                  # float
                float(row["PageValues"]),                 # float
                float(row["SpecialDay"]),                 # float
                months[row["Month"]],                     # int 0–11
                int(row["OperatingSystems"]),             # int
                int(row["Browser"]),                      # int
                int(row["Region"]),                       # int
                int(row["TrafficType"]),                  # int
                1 if row["VisitorType"] == "Returning_Visitor" else 0,  # int 1 or 0
                1 if row["Weekend"] == "TRUE" else 0      # int 1 or 0
            ])

            # Label is 1 if the user made a purchase, 0 otherwise
            labels.append(1 if row["Revenue"] == "TRUE" else 0)

    return evidence, labels


def train_model(evidence, labels):
    """
    Given a list of evidence lists and a list of labels, return a
    fitted k-nearest neighbor model (k=1) trained on the data.
    """

    # KNN with k=1: classify based on the single nearest neighbor
    model = KNeighborsClassifier(n_neighbors=1)
    model.fit(evidence, labels)
    return model


def evaluate(labels, predictions):
    """
    Given a list of actual labels and a list of predicted labels,
    return a tuple (sensitivity, specificity).
    """

    # Count how many actual positives (purchases) were correctly predicted
    true_positives  = sum(1 for a, p in zip(labels, predictions) if a == 1 and p == 1)

    # Count how many actual negatives (no purchase) were correctly predicted
    true_negatives  = sum(1 for a, p in zip(labels, predictions) if a == 0 and p == 0)

    # Total actual positives and negatives in the test set
    total_positives = labels.count(1)
    total_negatives = labels.count(0)

    # Sensitivity = true positive rate
    sensitivity = true_positives / total_positives

    # Specificity = true negative rate
    specificity = true_negatives / total_negatives

    return sensitivity, specificity


if __name__ == "__main__":
    main()