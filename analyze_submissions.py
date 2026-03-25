import json
import urllib.request
import urllib.error
from collections import defaultdict
import sys

def download_submissions(contest_id, count=100000):
    url = f"https://codeforces.com/api/contest.status?contestId={contest_id}&from=1&count={count}"

    print(f"Downloading submissions from contest {contest_id}...")
    print(f"URL: {url}")
    print()

    try:
        with urllib.request.urlopen(url) as response:
            data = json.loads(response.read().decode())

        if data.get('status') != 'OK':
            print(f"Error: API returned status '{data.get('status')}'")
            if 'comment' in data:
                print(f"Comment: {data['comment']}")
            sys.exit(1)

        print(f"Successfully downloaded {len(data.get('result', []))} submissions!")
        print()
        return data

    except urllib.error.HTTPError as e:
        print(f"HTTP Error {e.code}: {e.reason}")
        sys.exit(1)
    except urllib.error.URLError as e:
        print(f"URL Error: {e.reason}")
        sys.exit(1)
    except Exception as e:
        print(f"Error downloading data: {e}")
        sys.exit(1)


def analyze_submissions(data):
    submissions = data.get('result', [])

    user_languages = defaultdict(lambda: defaultdict(int))

    for submission in submissions:
        author = submission.get('author', {})
        members = author.get('members', [])

        if members:
            user_handle = members[0].get('handle', 'Unknown')
            language = submission.get('programmingLanguage', 'Unknown')
            user_languages[user_handle][language] += 1
    return user_languages


def print_analysis(user_languages):
    print("=" * 80)
    print("PROGRAMMING LANGUAGE USAGE BY USER")
    print("=" * 80)
    print()

    for user in sorted(user_languages.keys()):
        print(f"User: {user}")
        print("-" * 40)

        languages = user_languages[user]
        total_submissions = sum(languages.values())

        sorted_langs = sorted(languages.items(), key=lambda x: x[1], reverse=True)

        for language, count in sorted_langs:
            percentage = (count / total_submissions) * 100
            print(f"  {language:30s}: {count:4d} ({percentage:5.1f}%)")

        print(f"  {'TOTAL':30s}: {total_submissions:4d}")
        print()

    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"Total users: {len(user_languages)}")

    all_languages = defaultdict(int)
    for user_langs in user_languages.values():
        for lang, count in user_langs.items():
            all_languages[lang] += count

    total_submissions = sum(all_languages.values())
    print(f"Total submissions: {total_submissions}")
    print()
    print("Overall language distribution:")
    print("-" * 40)

    sorted_all_langs = sorted(all_languages.items(), key=lambda x: x[1], reverse=True)
    for language, count in sorted_all_langs:
        percentage = (count / total_submissions) * 100
        print(f"  {language:30s}: {count:4d} ({percentage:5.1f}%)")

def main():
    if len(sys.argv) > 1:
        try:
            contest_id = int(sys.argv[1])
        except ValueError:
            print(f"Error: Invalid contest ID '{sys.argv[1]}'. Please provide a number.")
            sys.exit(1)

    data = download_submissions(contest_id)
    user_languages = analyze_submissions(data)
    print_analysis(user_languages)

if __name__ == '__main__':
    main()