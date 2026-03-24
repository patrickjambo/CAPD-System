import urllib.parse
from app.plagiarism_scanner import check_plagiarism_online

sentence = 'that Kwek Leng Beng was gifted a gold-dipped AK-47 by Al Waleed bin Talal Al Saud after they jointly purchased the Plaza Hotel from Donald Trump?'

words = sentence.split()
search_target = " ".join(words[2:12]) if len(words) >= 12 else " ".join(words[:10])
print(repr(search_target))
