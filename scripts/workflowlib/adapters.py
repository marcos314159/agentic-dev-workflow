"""Lê subconjuntos documentados de quatro formatos sintéticos de relatório."""

from xml.etree import ElementTree

from .local import Invalid, bounded_int
from .policy import json_data


def severity(levels):
    return max(levels, key=("none", "low", "medium", "high", "critical").index, default="none")


def array(value):
    if type(value) is not list:
        raise Invalid("invalid_result")
    return value


def semgrep(data):
    obj = json_data(data)
    if array(obj["errors"]):
        raise Invalid("analysis_incomplete")
    levels = {"INFO": "low", "WARNING": "medium", "ERROR": "high"}
    results = array(obj["results"])
    return severity([levels[item["extra"]["severity"]] for item in results]), len(results)


def sonarqube(data):
    gate = json_data(data)["projectStatus"]
    levels = {"OK": "none", "WARN": "medium", "ERROR": "high"}
    conditions = array(gate["conditions"])
    if not conditions:
        raise Invalid("analysis_incomplete")
    measured = severity([levels[c["status"]] for c in conditions])
    overall = levels[gate["status"]]
    if severity([overall, measured]) != overall:
        raise Invalid("inconsistent_result")
    return overall, len(conditions)


def eslint(data):
    files = array(json_data(data))
    if not files:
        raise Invalid("analysis_incomplete")
    findings = []
    for file in files:
        messages = [bounded_int(m["severity"], 1, 2) for m in array(file["messages"])]
        for number, name in ((1, "warningCount"), (2, "errorCount")):
            if type(file[name]) is not int or file[name] != messages.count(number):
                raise Invalid("inconsistent_result")
        findings.extend("high" if level == 2 else "medium" for level in messages)
    return severity(findings), len(findings)


def junit(data):
    # O formato da fixture permite apenas UTF-8 sem DTD ou declarações externas.
    xml = data.decode("utf-8-sig")
    if "<!" in xml:
        raise Invalid("invalid_result")
    root = ElementTree.fromstring(xml)
    cases = list(root)
    if root.tag != "testsuite" or not cases or any(case.tag != "testcase" for case in cases):
        raise Invalid("invalid_result")
    counts = {"failure": 0, "error": 0, "skipped": 0}
    for case in cases:
        children = list(case)
        if len(children) > 1 or (children and children[0].tag not in counts):
            raise Invalid("invalid_result")
        if children:
            counts[children[0].tag] += 1
    expected = {"tests": len(cases), "failures": counts["failure"], "errors": counts["error"], "skipped": counts["skipped"]}
    if any(root.get(key) != str(value) for key, value in expected.items()):
        raise Invalid("inconsistent_result")
    return ("high" if any(counts.values()) else "none"), len(cases)


READERS = {"semgrep": semgrep, "sonarqube": sonarqube, "eslint": eslint, "junit": junit}


def analyze(name, data):
    try:
        return READERS[name](data)
    except (KeyError, IndexError, TypeError, ValueError, ElementTree.ParseError):
        raise Invalid("invalid_result") from None
