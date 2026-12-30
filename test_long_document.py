
from summarizer import summarize_text

# --------------------------------
# SAMPLE LONG DOCUMENT
# --------------------------------

long_text = """
ARTIFICIAL INTELLIGENCE IN HEALTHCARE

Artificial intelligence is improving healthcare by helping
medical professionals detect diseases at an earlier stage.
Machine learning systems can examine X-rays, MRI scans and
other medical images to identify abnormalities. AI tools can
also analyze patient records and help doctors estimate the
risk of certain diseases. However, these systems should
support medical professionals rather than replace their
clinical judgement. Patient privacy and the protection of
medical information remain important concerns.

ARTIFICIAL INTELLIGENCE IN EDUCATION

AI is changing education by providing personalized learning
experiences. Intelligent tutoring systems can identify areas
where students struggle and recommend suitable learning
materials. Teachers can use AI tools to prepare lessons,
evaluate student progress and reduce repetitive administrative
work. Online learning platforms can also adjust the difficulty
of exercises according to individual performance. However,
schools must ensure that students do not become completely
dependent on automated tools. Human interaction and critical
thinking remain essential parts of education.

AI IN AGRICULTURE

Agriculture is another industry benefiting from artificial
intelligence. Farmers can use drones and satellite images to
monitor crop health and identify areas affected by pests.
AI-powered systems can analyze soil conditions and weather
information to recommend suitable irrigation schedules.
These technologies may reduce water consumption and improve
crop productivity. Automated machines can also assist with
planting and harvesting. However, small farmers may struggle
to afford advanced equipment, and reliable internet access
is not available in every rural area.

AI IN BANKING AND FINANCE

Banks and financial institutions use AI to detect suspicious
transactions and prevent financial fraud. Machine learning
algorithms examine transaction patterns and identify unusual
activities that may indicate unauthorized access. AI chatbots
can answer common customer questions and provide basic
financial information. Financial companies also use predictive
models to study market trends and assess credit risks.
However, automated financial decisions must be monitored
carefully because inaccurate data can lead to unfair outcomes.
Strong cybersecurity measures are necessary to protect
customers and financial information.

AI IN TRANSPORTATION

Artificial intelligence is helping improve transportation
systems. Navigation applications analyze traffic conditions
and recommend faster routes to drivers. Public transport
operators can use predictive systems to estimate passenger
demand and improve scheduling. Self-driving vehicle research
uses cameras, sensors and machine learning to recognize roads,
traffic signals and nearby objects. AI can also support
predictive maintenance by identifying possible vehicle
problems before equipment fails. Despite these developments,
safety, legal responsibility and infrastructure remain
important challenges for autonomous transportation.

AI AND CYBERSECURITY

As digital technology expands, cybersecurity has become
increasingly important. Artificial intelligence can identify
unusual network activity and help security teams detect
potential cyberattacks. Automated systems can examine large
amounts of security information much faster than manual
methods. They can also help organizations respond to threats
and identify weaknesses in computer networks. However,
cybercriminals may also use AI to create more convincing
fraudulent messages and develop sophisticated attacks.
Therefore, organizations need updated security systems,
trained professionals and responsible use of AI technology.

CHALLENGES AND FUTURE DEVELOPMENT

Although artificial intelligence offers many benefits, it
also creates concerns involving privacy, unemployment,
algorithmic bias and accountability. Some jobs may change
because automated systems can perform repetitive tasks.
Governments and organizations need suitable policies to
protect individuals and ensure responsible development.
AI systems should be tested for accuracy, transparency
and fairness before being widely adopted.

The future of artificial intelligence will depend on
continued scientific research, improved computing technology
and cooperation between governments, businesses and
educational institutions. Artificial intelligence has the
potential to improve productivity and solve important
problems, but its development must consider human needs,
social responsibility and public safety.
"""


# --------------------------------
# RUN LONG DOCUMENT TEST
# --------------------------------

print("Loading and testing long document summarization...")

print("Original word count:", len(long_text.split()))

for length in ["Short", "Detailed"]:

    print("\n" + "=" * 50)
    print(f"{length.upper()} SUMMARY")
    print("=" * 50)

    summary = summarize_text(
        long_text,
        summary_length=length
    )

    print(summary)

    print("\nSummary word count:", len(summary.split()))


print("\nLong document summarization test completed!")
