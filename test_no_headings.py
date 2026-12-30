
from summarizer import summarize_text

article = """
Artificial intelligence is changing the way people work and communicate. Modern organizations use intelligent software to process information and automate repetitive tasks. These systems can help businesses improve efficiency and reduce operational costs.

Machine learning is an important part of artificial intelligence. It allows computer systems to learn patterns from historical data and make predictions. Applications include customer recommendations, fraud detection and predictive maintenance.

However, artificial intelligence also creates challenges. Organizations must protect personal information and ensure that automated decisions are fair. Poor-quality training data can produce inaccurate results and reinforce bias.

Governments and technology companies are investing in research to improve AI systems. Education and workforce training will also become important as automation changes existing jobs and creates new career opportunities.

Responsible development, transparency and human supervision will be essential for the successful adoption of artificial intelligence in the future.
"""

summary = summarize_text(
    article,
    summary_length="Medium"
)

print("\n========== SUMMARY ==========")
print(summary)

print("\nSummary word count:", len(summary.split()))
