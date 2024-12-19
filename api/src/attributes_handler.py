import pandas as pd
import re
import os
import zipfile
import csv


def _download(url, path=None):
    import urllib.request

    # Get the file name from the URL
    if path is None:
        file_name = os.path.basename(url)
    else:
        file_name = path

    try:
        with urllib.request.urlopen(url) as response:
            total_size = response.getheader("Content-Length")
            total_size = int(total_size) if total_size else None

            with open(file_name, "wb") as out_file:
                chunk_size = 1024
                downloaded = 0

                while True:
                    chunk = response.read(chunk_size)
                    if not chunk:
                        break
                    out_file.write(chunk)
                    downloaded += len(chunk)

        print(f"Downloaded {url}" + " " * 50)
    except Exception as e:
        print(f"Error downloading file: {e}")


def _extract_nested_zip(file, folder):
    os.makedirs(folder, exist_ok=True)
    with zipfile.ZipFile(file, "r") as zfile:
        zfile.extractall(path=folder)
    os.remove(file)
    for root, dirs, files in os.walk(folder):
        for filename in files:
            if filename.endswith(".zip"):
                _extract_nested_zip(
                    os.path.join(root, filename), os.path.join(root, filename[:-4])
                )


def read_csv(url, **kwargs):
    url = url.replace("\\", "/")
    if ".zip/" in url:
        url, path = url.split(".zip/", 1)
        extract_to = "data/"
        if "/" not in path:
            extract_to += url.split("/")[-1]
            path = os.path.join(url.split("/")[-1], path)
        path = os.path.join("data", path)
        url += ".zip"
        temp = "data/" + url.split("/")[-1]
        if not os.path.exists(path):
            os.makedirs(os.path.join(*path.split("/")[:-1]), exist_ok=True)
            _download(url, temp)
            _extract_nested_zip(temp, extract_to)
    else:
        shortened = "/".join(url.split("/")[-4:])
        path = "data/" + shortened
        if not os.path.exists(path):
            os.makedirs("/".join(path.split("/")[:-1]), exist_ok=True)
            _download(url, path)
    if "delimiter" in kwargs:
        return pd.read_csv(path, **kwargs)

    with open(path, "r") as file:
        sample = file.read(1024)
        sniffer = csv.Sniffer()
        delimiter = sniffer.sniff(sample).delimiter
        delimiter = str(delimiter)
    return pd.read_csv(path, delimiter=delimiter, **kwargs)


def sensitive_attributes_suggestions(
        csv_url: str, domain_attributes: list[str], delimiter: str = ";"
) -> list[str]:
    try:
        print(f'Path: {csv_url}')
        df = read_csv(csv_url, on_bad_lines="skip")
        print(df.columns)
        words_in_dataset = set()
        lower_domain_attributes = [x.lower() for x in domain_attributes]
        for word in df.columns:
            if len(word.strip()) > 0:
                if word.lower() in lower_domain_attributes:
                    print(f"Found {word}")
                    words_in_dataset.add(word)
        result_list = sorted(list(dict.fromkeys(words_in_dataset)))
        print(result_list)
        return result_list
    except Exception as e:
        print(e)
        return domain_attributes


def sensitive_attributes_suggestions_from_domain_path(
        csv_url: str, domain_attributes_path: str, delimiter: str = "','"
) -> list[str]:
    try:
        df = pd.read_csv(csv_url, delimiter=delimiter, on_bad_lines="skip")
        # print(df.columns)
        with open(domain_attributes_path, "r") as f:
            words = f.read().splitlines()
        words_in_dataset = set()
        separator = "_||--||_"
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
