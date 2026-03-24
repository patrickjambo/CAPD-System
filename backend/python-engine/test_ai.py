from app.main import analyze_text

text = """Artificial intelligence has become one of the most transformative technologies in
modern society. It refers to the simulation of human intelligence in machines that
are programmed to think and act like humans. These systems are capable of
learning, reasoning, and self-correction, making them highly valuable in a wide
range of industries. As technology continues to evolve, artificial intelligence is
playing an increasingly important role in solving complex problems and
improving efficiency.
Machine learning, a subset of artificial intelligence, focuses on the development
of algorithms that allow computers to learn from and make predictions based on
data. This process involves training models using large datasets, enabling
systems to identify patterns and make decisions with minimal human
intervention. The rapid growth of data availability has significantly contributed to
the advancement of machine learning technologies.
One of the most widely used applications of artificial intelligence is in natural
language processing. This area enables machines to understand, interpret, and
generate human language. It is commonly used in chatbots, virtual assistants,
and translation systems. As a result, communication between humans and
machines has become more seamless and efficient.
Despite its many advantages, artificial intelligence also presents several
challenges. Issues such as data privacy, security, and ethical concerns have
become increasingly important. There is also the risk of bias in AI systems, which
can lead to unfair outcomes if not properly addressed. Therefore, it is essential to
develop responsible AI systems that prioritize fairness and transparency.
In conclusion, artificial intelligence continues to shape the future of technology
and society. Its ability to automate processes and provide intelligent insights
makes it a powerful tool in various fields. However, it is important to address the
challenges associated with its use to ensure that it benefits everyone. As
research and innovation continue, artificial intelligence is expected to become
even more advanced and impactful."""

results, stats = analyze_text(text)
print("Stats:")
print("Readability:", stats.readability_score)
print("Burstiness Variance:", stats.burstiness_variance)
print("Hybrid Entropy:", stats.hybrid_entropy)
print("Repetition Index:", stats.repetition_index)
print("Structure Uniformity:", stats.structure_uniformity)

print("\nSentence AI Scores:")
for res in results:
    print(f"[{res.ai_score:.2f} | AI: {res.is_ai}] {res.text}")

