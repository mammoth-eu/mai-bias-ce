import pandas as pd
import re


def sensitive_attributes_suggestions(
    csv_url: str, domain_attributes_path: str, delimiter: str = "','"
) -> list[str]:
    try:
        df = pd.read_csv(csv_url, delimiter=delimiter, on_bad_lines="skip")
        # print(df.columns)
        with open(domain_attributes_path, "r") as f:
            words = f.read().splitlines()
        words_in_dataset = set()
        separator = "|--|"
        all_titles = separator.join(df.columns)
        print(all_titles)
        for word in words:
            if len(word.strip()) > 0:
                places = [
                    m.start() for m in re.finditer(word.lower(), all_titles.lower())
                ]
                # print(f"Reg exp: {places}")
                for index in places:
                    # print(f"Found {word}")
                    start = all_titles.rfind(separator, 0, index)
                    start = start + 1 if start == -1 else start + len(separator)
                    end = all_titles.find(separator, index)
                    if end == -1:
                        end = len(all_titles)
                    # print(f"Start {start}, end {end}")
                    found_word = all_titles[start:end]
                    # print(found_word)
                    words_in_dataset.add(found_word)
        result_list = sorted(list(dict.fromkeys(words_in_dataset)))
        print(result_list)
        return result_list
    except Exception as e:
        print(e)
        return []
