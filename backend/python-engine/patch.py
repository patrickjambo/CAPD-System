from app.main import analyze_text, calculate_advanced_metrics

def check_ai():
    text = """Artificial intelligence has fundamentally transformed the landscape of modern education in
numerous significant ways. Students now have access to a wide range of AI-powered tools that
can assist them in completing academic assignments more efficiently. Furthermore, educators
have begun to incorporate AI technologies into their teaching methodologies to enhance the
overall learning experience. It is important to note that while these advancements present many
opportunities, they also introduce challenges related to academic integrity. Therefore,
institutions must develop comprehensive policies to address the ethical use of artificial
intelligence in academic settings.Climate change represents one of the most pressing
environmental challenges facing humanity in the twenty-first century. Scientific research has
consistently demonstrated that rising global temperatures are primarily caused by the increased
concentration of greenhouse gases in the atmosphere. These gases, which include carbon
dioxide and methane, trap heat from the sun and prevent it from escaping into space. As a
result, global temperatures have increased significantly over the past century, leading to a range
of adverse environmental consequences. It is therefore essential that governments, businesses,
and individuals take immediate and coordinated action to reduce greenhouse gas emissions
and mitigate the effects of climate change.The human immune system is a complex network of
cells, tissues, and organs that work together to defend the body against harmful pathogens.
When a foreign substance enters the body, the immune system activates a series of responses
designed to identify and eliminate the threat. White blood cells, also known as leukocytes, play
a central role in this process by detecting and destroying bacteria, viruses, and other foreign
agents. Additionally, the immune system has the remarkable ability to remember previous
infections, allowing it to respond more effectively to future encounters with the same pathogen.
This adaptive immunity is the fundamental principle upon which vaccines are designed and
administered.Economic inequality refers to the unequal distribution of income and wealth within
a society or between different nations. This phenomenon has been observed across the world
and has significant implications for social stability, public health, and individual well-being.
Research has shown that high levels of economic inequality are associated with reduced social
mobility, increased rates of crime, and poorer health outcomes for the general population.
Moreover, economic inequality can hinder overall economic growth by limiting the purchasing
power of lower-income individuals and reducing their ability to invest in education and other
productive activities. Addressing economic inequality therefore requires a multifaceted approach
involving both policy interventions and structural reforms.The development of renewable energy
technologies has become an increasingly important priority for nations seeking to reduce their
dependence on fossil fuels and transition toward more sustainable energy systems. Solar and
wind energy, in particular, have experienced dramatic reductions in cost over the past decade,
making them competitive with traditional energy sources in many regions of the world.
Furthermore, advances in energy storage technology have helped to address the intermittent
nature of renewable energy generation, enabling more reliable and consistent power supply.
Governments have responded to these developments by implementing a variety of policies
designed to accelerate the adoption of renewable energy, including subsidies, tax incentives,
and regulatory frameworks that promote investment in clean energy infrastructure.The
relationship between technology and academic performance has been a subject of extensive
scholarly debate in recent years. Researchers have consistently highlighted both the potential
benefits and the significant risks associated with the integration of digital tools into educationalenvironments. It is widely acknowledged that technology can enhance access to information,
facilitate collaborative learning, and support students with diverse learning needs. However, it is
equally important to recognize that the misuse of technology, particularly through the use of
artificial intelligence tools to generate academic content, poses a serious threat to the integrity
of educational institutions worldwide.I started noticing it first in my second-year biology class —
the papers all began to sound alike. Not plagiarised exactly, just... smooth. Too smooth. The
kind of smooth you get when nothing surprising has happened to the writer. My students back
home in Musanze used to make errors that were theirs alone — a Kinyarwanda phrase slipping
through, a metaphor that only made sense if you knew the village market. Those errors were
fingerprints. The new papers had no fingerprints. That's when I started looking for a better way
to check.Photosynthesis is the biological mechanism by which green plants, algae, and certain
bacteria convert light energy — primarily from the sun — into chemical energy that is stored in
the form of glucose. This process takes place mainly in the chloroplasts of plant cells, where the
green pigment chlorophyll is located. The overall reaction consumes carbon dioxide and water
while releasing oxygen as a byproduct, making photosynthesis the primary source of oxygen in
Earth's atmosphere. Without this process, life as we know it on Earth would not be possible, as
it forms the foundation of almost all food chains and energy cycles in the natural world."""

    raw_sentences = [s.strip() for s in text.replace("\n", " ").split('.') if len(s.strip()) > 5]
    stats = calculate_advanced_metrics(text, raw_sentences)
    
    base_ai_prob = 0.0
    
    # Pillar 1
    if stats.burstiness_variance < 5.0: base_ai_prob += 0.45
    elif stats.burstiness_variance < 7.0: base_ai_prob += 0.35
    elif stats.burstiness_variance < 9.5: base_ai_prob += 0.20
        
    # Pillar 2
    if stats.structure_uniformity < 22.0: base_ai_prob += 0.35
    elif stats.structure_uniformity < 30.0: base_ai_prob += 0.25
    elif stats.structure_uniformity < 38.0: base_ai_prob += 0.15

    # Pillar 3
    if stats.repetition_index > 93.0: base_ai_prob += 0.20
    elif stats.repetition_index > 86.0: base_ai_prob += 0.10
        
    # Pillar 4
    if stats.hybrid_entropy > 84.0 and stats.burstiness_variance < 10.0: 
        base_ai_prob += 0.20
        
    target_ai_prob = min(0.98, base_ai_prob)
    print("New Base:", target_ai_prob)
    
check_ai()
