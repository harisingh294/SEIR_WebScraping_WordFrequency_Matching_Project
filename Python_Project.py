import sys # It help to take input from command line and it also have system releted informatation.
import re # it use for matching pattern and word matching.
import requests # It use for user to server communication ( data exchange with the help of https and apis through dns)
from bs4 import BeautifulSoup # It convert row html text into readable form, make easy to extract title body and links.
from collections import Counter #It provide specilized container like list,dict.
import urllib3 #It use to check website is ssl certified or not mean sequire or not..

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def page_load(website_link):
    try:

        user_identity = {"User-Agent": "Mozilla/5.0"} # Mozilla provide browser identit not otherwise requist looks lit bot.
        response = requests.get(website_link, timeout=5, headers=user_identity , verify=False)

        response.raise_for_status()

        return response.text
    except:
        print("Error occurred while loading page")
        return None

def read_page(html_page):
    data = BeautifulSoup(html_page, "html.parser")# Here beautiful soup parsing row text into readable formate data.
    
    if data.title:
        page_name = data.title.string
    else:
        page_name = "Title not found"

    body_text = ""
    if data.body:
        body_text = data.body.get_text(" ", strip=True)

    all_links_list = []

    for all_anchor_tag in data.find_all("a"):
        clean_link = all_anchor_tag.get("href") # It providing clean all hyperlink of the page..

        if clean_link:
            all_links_list.append(clean_link)

    return page_name, body_text, all_links_list

def count_words(text):
    Lower_text = text.lower()
    seprate_list_words = re.findall(r"[A-Za-z0-9]+", Lower_text)
    return Counter(seprate_list_words)

def neumeric_value(string_word): # Calculating uniqe code unit of every words..
    base = 53
    modulus = 2**64 # Use for avoiding long wtring overflow.
    result = 0
    multiplier = 1

    for ch in string_word:
        result = (result + ord(ch) * multiplier) % modulus
        multiplier = (multiplier * base) % modulus

    return result

def build_simhash(freq):
    score = [0] * 64 # Create a list of 64 zeros to keep track of each bit's score..

    for word, character in freq.items():
        hash_key = neumeric_value(word)

        for i in range(64):
            if hash_key & (1 << i):
                score[i] += character
            else:
                score[i] -= character

    final_hash = 0  # create final 64-bit hash
    for i in range(64):
        if score[i] > 0:
            final_hash |= (1 << i)

    return final_hash

def check_similarity(hash_value1, hash_value2): # two hash value how much similer to each other..

    different = hash_value1 ^ hash_value2
    different_bits = bin(different).count("1")
    same_bits = 64 - different_bits
    return same_bits, (same_bits / 64) * 100

def run(website_link, name):
    print("\n", name)

    page = page_load(website_link)

    if page is None:
        return 0
    title, text, links = read_page(page)

    freq = count_words(text)
    sim = build_simhash(freq)

    print("Page title:", title)
    print("\n Some text from page:\n", text[:500])

    print("\nLinks found:")
    for l in links:
        print(l)

    return sim

if len(sys.argv) < 3:
    print("Run like this: python project.py <URL1> <URL2>")
    sys.exit(1)

website_1 = sys.argv[1]
website_2= sys.argv[2]

hash_value_1 = run(website_1, "First Page")
hash_value_2 = run(website_2, "Second Page")

print("\n Final Result.")

similarity_persentage = check_similarity(hash_value_1, hash_value_2)# function calling 
common_bits = check_similarity(hash_value_1, hash_value_2)# function calling 



print("Hash value 1:", hash_value_1)
print("Hash value 2:", hash_value_2)
print("Matching bits:", common_bits,"%")