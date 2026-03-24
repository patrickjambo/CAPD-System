from app.main import calculate_advanced_metrics

text = """Robert Poore (20 March 1866 – 14 July 1938) was an Anglo-Irish cricketer and British
Army officer. He featured most prominently in first-class cricket playing county cricket for
Hampshire, where he gained a reputation as a batsman. Poore also played first-class
cricket in India for the Europeans in the Bombay Presidency Matches. He began his
military service in the Volunteer Force with the 3rd (Royal Wiltshire Militia) Battalion of
the Wiltshire Regiment. From there, he transferred to the 7th Hussars. Poore served in
the Second Matabele War in Southern Africa and later in the Second Boer War from
1899 to 1902, during which he was seconded to the Mounted Military Police and served
as provost marshal at Army Headquarters Pretoria. Decorated with the Distinguished
Service Order during the war, Poore served in the First World War between 1914 and
1918, commanding the Jhansi Brigade of the British Indian Army, for which he was
appointed Companion of the Order of the Indian Empire."""

sents = [s.strip() for s in text.replace('\n', ' ').split('. ') if len(s) > 5]
stats = calculate_advanced_metrics(text, sents)
print("Burstiness Variance:", stats.burstiness_variance)
print("Repetition Index:", stats.repetition_index)
print("Structure Uniformity:", stats.structure_uniformity)
