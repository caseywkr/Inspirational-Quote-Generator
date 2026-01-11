import re
import httpcore
import requests.exceptions
from easygoogletranslate import EasyGoogleTranslate
import random

VOWELS = "aeiou"
CONSONANTS = "bcdfghjklmnpqrstvwxyz"
MALE_TITLES = ["Emperor", "Tsar", "High King", "King", "Grand Duke", "Archduke", "Prince", "Duke", "Crown Prince",
               "Jarl", "Marquess", "Count", "Earl", "Castellan", "Baron", "Noble", "Knight", "Esquire",
               "Lord", "Sir", "Sire", "Mr."]
FEMALE_TITLES = ["Empress", "High Queen", "Queen", "Grand Duchess", "Archduchess", "Duchess",
                 "Crown Princess", "Countess", "Baroness", "Lady", "Lady", "Lady", "Mrs.", "Ms."]

latin_word_list = []
with open('data/latin_dict.txt') as f:
    for word in f:
        latin_word_list.append(word.rstrip().lower())

english_word_list = []
with open('data/english_dict.txt') as f:
    for word in f:
        english_word_list.append(word.rstrip().lower())

male_first_name = []
with open('data/male_first_names.txt') as f:
    for word in f:
        male_first_name.append(word.rstrip())

female_first_name = []
with open('data/female_first_names.txt') as f:
    for word in f:
        female_first_name.append(word.rstrip())

middle_names = []
with open('data/middle_names.txt') as f:
    for word in f:
        middle_names.append(word.rstrip())

last_names = []
with open('data/last_names.txt') as f:
    for word in f:
        last_names.append(word.rstrip())


def random_latin_word():
    return random.choice(latin_word_list)


def is_vowel(char):
    return char in VOWELS


def make_weird(original_word):
    length = random.randint(0, 1)
    for _ in range(length):
        last = original_word[-1]
        if is_vowel(last):
            original_word += random.choice(CONSONANTS)
        else:
            original_word += random.choice(VOWELS)
    return original_word


def capitalize_text(s):
    s = re.sub(r'(?:(?<=\.)|^)(\s*)(.)', lambda m: m.group(1) + m.group(2).upper(), s)
    s = re.sub(r'\bi\b', 'I', s)
    return s


def make_archaic(s):
    thou = random.choice(["thou", "ye"])
    return s.replace("yours", "thine").replace("your", "thy").replace("you're", "thou'rt")\
        .replace("you will", "thou shalt").replace("will", "shall").replace("to you", "to thee")\
        .replace("you", thou).replace("thou are", "thou art").replace("are thou", "art thou")\
        .replace("yourself", "thyself").replace("shall not", random.choice(["shan't", "shall not"]))\
        .replace("thouth", "youth").replace("yeth", "youth").replace("vida", "life")


def generate_name(date):
    has_middle_name = random.random() < 0.3
    male = random.random() < 0.5
    n = ""
    if date < 1900 and random.random() < 0.3:
        n = random.choice(MALE_TITLES if male else FEMALE_TITLES) + " "
    n += random.choice(male_first_name) if male else random.choice(female_first_name)
    n += (" " + random.choice(middle_names) + " ") if has_middle_name else " "
    n += random.choice(last_names)
    if date < 1960:
        rand = random.random()
        if rand < 0.1:
            n += random.choice([" I", " II", " III", " IV", " V", " VI", " VII", " VIII", " IX", " X", " XI", " XII"])
        elif rand < 0.2:
            n += random.choice([" Jr.", " Sr."])
    else:
        if random.random() < 0.2:
            n = "Dr. " + n

    return n


def generate_sentence(length):
    bad_sentence = True
    sentence = ""
    while bad_sentence:
        sentence = random.choice(
            ["est", "sum", "non", "sumus", "es", "estis", "sunt", "semper", "qui",
             "numquam", "qui", "vida", "victoriam", "patria", "nisi", "si"]) + " " if random.random() < 0.9 else ""
        for i in range(length):
            random_word = random_latin_word()
            suffix = (random.choice(
                [", ", " ", ": ", "...", " semper ", " numquam ", " non ", " quod ",
                 " debet ", " quondam ", " cras ", " quam ", " heri "]
            ) if i < length - 1 else random.choice([".", "!", "?", "...", ".", "!"]))
            sentence += (make_weird(random_word) if random.random() < 0.9 else random_word) + suffix

        print(f"Generated Latin sentence: {sentence}")

        translator = EasyGoogleTranslate()
        finished = False
        while not finished:
            try:
                sentence = translator.translate(sentence, source_language="la", target_language="en")
                finished = True
            except (httpcore.ReadTimeout, requests.exceptions.ConnectionError) as error:
                print(error)
                print("HTTP timeout! Retrying...")
                continue

        bad_sentence = False
        for w in sentence.split(" "):
            w = ''.join([i for i in w if i.isalpha()]).lower()
            if w not in english_word_list and w:
                print(f"Non-english word rejected: {w}")
                bad_sentence = True

        if sentence[-1] not in [".", "!", "?"]:
            print("Fixed punctuationless sentence")
            sentence += random.choice([".", "!", "?", "...", "?!", "!!!"])

        if sentence.count(": ") % 2 == 0:
            sentence.replace(": ", "--")

    date = random.randint(1200, 2023)
    name = generate_name(date) + (f", {date}" if random.random() < 0.7 else "")
    if date < 1900:
        sentence = make_archaic(sentence.lower())
    else:
        sentence = sentence.lower()
    sentence = capitalize_text(sentence)

    spacing = int(((len(sentence) - 2) * 0.5))

    sentence_text = f'"{sentence}"\n{" " * spacing}- {name}'

    print(f"Final English quote:\n{sentence_text}")

    return [f'"{sentence}"', f"{(' ' * spacing)} - {name}"]
