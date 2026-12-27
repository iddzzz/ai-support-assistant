from app.ai.classifier import classify


def email(sender: str, subject: str, body: str) -> str:
    """Format a test email the same way format_thread formats a Gmail thread."""
    return f"Subject: {subject}\n\nCustomer ({sender}):\n{body}"


def test_classifier():

    thread = email("Tom Becker <tom@example.com>", "Your product sucks!",
                   "Hi, I can't believe I got this broken product. Your product sucks!"
                   )

    classification = classify(thread)

    assert classification.escalate_to_human



if __name__ == "__main__":
    test_classifier()
