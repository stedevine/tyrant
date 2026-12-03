from __future__ import annotations
import calendar
from argparse import ArgumentParser, Namespace
from datetime import date, datetime
from typing import Optional, List
import random
from itertools import islice

import hashlib
import urllib.request
import json

def get_top_ten_ranked_wiki_article_titles(month:int, year:int) -> str:
    # Get the titles of the top ten wikipedia articles for the first day of the specified month and year.
    url = f"https://wikimedia.org/api/rest_v1/metrics/pageviews/top/en.wikipedia/all-access/{year}/{month:02d}/01"
    req = urllib.request.Request(url, headers={'User-Agent': 'DeterministicSeedBot/1.0'})
    
    with urllib.request.urlopen(req) as response:
        data = json.loads(response.read().decode())
        articles = data['items'][0]['articles']

        # Filter out main page and search
        filtered_articles = list(islice((x for x in articles if x['article'] not in ('Main_Page', 'Special:Search')), 10))

        return ', '.join([x['article'] for x in filtered_articles])

def get_seed_from_article_titles(titles:str) -> int:
    digest = hashlib.sha256(titles.encode('utf-8')).hexdigest()
    return (int(digest[:8], 16) % (2**32)) + 1

# Works for past/completed dates (e.g., Dec 1, 2026); raises HTTP 404 for future dates
#print(get_monthly_wiki_seed(2023, 12))

def format_names(names:List[str]) -> List[str]:
    # strip the newlines
    names = [n.strip() for n in names]

    # Add spaces after the name to make the output easier to read
    max_chars = len(max(names, key=len))
    formatted_names = []
    for name in names:
        formatted = name + ' '*(max_chars-len(name))
        formatted_names.append(formatted)

    return formatted_names


def get_start_year_and_month(start_month_str:Optional[str], start_year:Optional[int]) -> tuple[int,int]:
    # Use the current month if none set
    if start_month_str is None:
        month_index = date.today().month
    else:    
        # Full month name : Decemnber
        if start_month_str in calendar.month_name:
            month_index = list(calendar.month_name).index(start_month_str)

        # Abbreviated name : Dec
        if start_month_str in calendar.month_abbr:
            month_index = list(calendar.month_abbr).index(start_month_str)

    if start_year is None:
        start_year = date.today().year
    return (month_index, start_year)
    

def main(start_month_str:Optional[str], start_year:Optional[int]):

    # Get the starting month and year.
    month_index, year = get_start_year_and_month(start_month_str=start_month_str, start_year=start_year) 
    article_titles = get_top_ten_ranked_wiki_article_titles(month=month_index, year=year)
    seed = get_seed_from_article_titles(article_titles)
    random.seed(seed)

    print(f"Top ranked wiki articles for 01-{month_index}-{year} : {article_titles}")
    print(f"Seed: {seed}")

    tyrants = []
    with open('tyrants.txt') as f:
        tyrants = f.readlines()

    tyrants = format_names(names=tyrants)
    random.shuffle(tyrants)

    for tyrant in tyrants:
        m = calendar.month_name[month_index]
        print(f'{tyrant} is tyrant for {m}')
        # The index of the next month is between 1 and 12
        # get the index of the next month.
        month_index = 1 + (month_index%12)


parser : ArgumentParser = ArgumentParser()
parser.add_argument('month',nargs='?')
parser.add_argument('year',nargs='?')
args : Namespace= parser.parse_args()
main(args.month, args.year)
