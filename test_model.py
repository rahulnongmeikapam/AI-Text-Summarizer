
from summarizer import summarize_text

sample_text = """
Renewable energy is becoming increasingly important as countries
look for ways to reduce pollution and address climate change.
Traditional energy sources such as coal, oil and natural gas
release greenhouse gases that contribute to global warming.

Solar energy is one of the fastest-growing renewable energy
sources. Solar panels convert sunlight into electricity and can
be installed on rooftops, buildings and large solar farms.
Wind energy is another important source. Wind turbines use the
movement of air to generate electricity without directly
producing harmful emissions.

Hydropower generates electricity using moving water, usually
from rivers and dams. It has been used for many years and can
produce large amounts of electricity. However, large dams can
affect nearby ecosystems and communities.

Despite its advantages, renewable energy also faces challenges.
Solar and wind power depend on weather conditions, making
electricity production variable. Energy storage systems,
including advanced batteries, can help solve this problem.
Governments and private companies are investing in better
technology and infrastructure to improve energy storage.

Renewable energy can create employment opportunities in
manufacturing, installation, maintenance and research.
It can also improve energy security by reducing dependence
on imported fossil fuels.

Although the transition requires investment and careful
planning, renewable energy has the potential to support
economic development and protect the environment.
Cooperation between governments, businesses and citizens
will be important in building a cleaner energy future.
"""

print("Generating summaries...")

for length in ["Short", "Medium", "Detailed"]:
    print(f"\n========== {length} Summary ==========")

    summary = summarize_text(
        sample_text,
        summary_length=length
    )

    print(summary)
    print(f"Word count: {len(summary.split())}")
