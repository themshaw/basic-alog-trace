#!/usr/bin/env python3
"""Rebuild the static index from local studio-verification traces.

Run from web/ using python3 ../scripts/build-lesson-covers.py, then
./node_modules/.bin/prettier --write src/components/lesson-previews.json.
"""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRACES = ROOT / ".cache/studio-verification/traces"
OUTPUT = ROOT / "web/src/components/lesson-previews.json"


def tree(values, current):
    # Convert compact level-order inputs to a fixed three-tier layout. Missing
    # children reserve a slot but do not consume children in the input.
    nodes = [None] * 7
    remaining = iter(values)
    nodes[0] = next(remaining)
    for i in range(3):
        if nodes[i] is not None:
            nodes[2*i+1] = next(remaining, None)
            nodes[2*i+2] = next(remaining, None)
    focus = nodes.index(current) if current is not None and nodes.count(current) == 1 else 0
    return {"kind": "tree", "values": nodes, "focus": focus}


def graph(data, state):
    for key in ("graph", "adj", "rooms"):
        if key in data:
            labels = list(range(len(data[key])))
            base = int(key == "adj")
            pairs = [[i, j-base] for i, row in enumerate(data[key]) for j in row]
            directed = key == "rooms" or "path" in state
            return network([i+base for i in labels], pairs, directed, state.get("path"))
    if "prerequisites" in data:
        return network(list(range(data["numCourses"])), [[j, i] for i, j in data["prerequisites"]], True)
    for key in ("edges", "connections", "tickets", "times", "flights", "equations"):
        if key in data:
            pairs = [row[:2] for row in data[key]]
            labels = list(dict.fromkeys(v for row in pairs for v in row))
            if key == "connections":
                labels = list(range(data["n"]))
            directed = key in ("times", "tickets", "flights")
            return network(labels, [[labels.index(i), labels.index(j)] for i, j in pairs], directed)
    if state.get("nodes"):
        nodes = state["nodes"]
        ids = [n["id"] for n in nodes]
        pairs = [[ids.index(e["from"]), ids.index(e["to"])] for e in state["edges"]]
        return network([n["label"] for n in nodes], pairs, True)


def network(labels, edges, directed, path=None):
    pairs = {(i, j) if directed else tuple(sorted((i, j)))
             for i, j in edges if i != j and max(i, j) < 6}
    return {"kind": "network", "values": labels[:6], "edges": sorted(pairs),
            "focus": path[-1] if path else 0, "directed": directed}


def matrix(rows, cell=None):
    preview = {"kind": "matrix", "rows": [list(row[:6]) for row in rows[:5]]}
    if cell and 0 <= cell[0] < 5 and 0 <= cell[1] < 6:
        preview["cell"] = cell
    return preview


def lesson_network(number, data, state):
    # A graph lesson can start from an adjacency list, an array of successor
    # IDs, an edge list, or a grid. Only the first three describe a network.
    if "graph" in data:
        labels = list(range(len(data["graph"])))
        edges = [(i, v) for i, row in enumerate(data["graph"]) for v in row]
        directed = number == 802
    elif number in (2359, 2374):
        labels = list(range(len(data["edges"])))
        edges = [(i, v) for i, v in enumerate(data["edges"]) if v >= 0]
        directed = True
    elif "redEdges" in data:
        labels = list(range(data["n"]))
        edges = data["redEdges"] + data["blueEdges"]
        directed = True
    else:
        key = next((k for k in ("edges", "roads", "trust", "dislikes", "richer") if k in data), None)
        if key is None:
            return
        edges = [row[:2] for row in data[key]]
        base = int(number in (886, 997, 1791, 2492))
        count = data.get("n") or max(v for row in edges for v in row) + 1 - base
        labels = list(range(base, count + base))
        edges = [(i - base, j - base) for i, j in edges]
        directed = number in (851, 997, 1557, 2192)
    if not 1 <= len(labels) <= 8:
        return
    # Preserve isolated vertices and arrows at both ends of reciprocal edges.
    pairs = {(i, j) if directed else tuple(sorted((i, j))) for i, j in edges if i != j}
    current = state.get("variables", {}).get("v")
    focus = labels.index(current) if current in labels else data.get("source", data.get("node1", 0))
    item = {"kind": "network", "values": labels, "edges": sorted(pairs),
            "focus": focus, "directed": directed}
    if "redEdges" in data:
        item["colors"] = ["red" if list(pair) in data["redEdges"] else "blue" for pair in item["edges"]]
    return item


def scalar_preview(problem, state):
    data, number = problem["defaultInput"], problem["number"]
    if number == 223:
        return matrix([[data[prefix+key] for key in ("x1", "y1", "x2", "y2")] for prefix in "ab"])
    if number == 576:
        return matrix([["" for _ in range(data["n"])] for _ in range(data["m"])],
                      [data["startRow"], data["startColumn"]])
    value = next(iter(data.values()))
    if number in (476, 693, 868, 1009, 2595):
        bits = list(f"{value:b}")
        return {"kind": "tiles", "values": bits, "active": [len(bits)-1], "badge": f"n = {value}"}
    if number in (233, 258, 556, 670, 1281, 1323, 1556, 2520, 2544):
        digits = list(str(value))
        return {"kind": "tiles", "values": digits, "active": [len(digits)-1]}
    # Pair the scalar inputs with a small, genuine first-step snapshot.
    # A lone n=5 tile would be identical for many unrelated recurrences.
    aliases = {"columnNumber": "列号", "turnedOn": "亮灯", "candies": "糖果", "numPeople": "人数",
               "dividend": "被除数", "divisor": "除数", "target": "目标", "left": "左", "right": "右",
               "numBottles": "瓶数", "numExchange": "兑换数", "lowLimit": "下界", "highLimit": "上界"}
    badge = "输入 " + " · ".join(f"{aliases.get(k,k)}={v}" for k, v in data.items())
    if number == 2466:
        badge = f"长度 {data['low']}~{data['high']} · 零×{data['zero']} · 一×{data['one']}"
    values = []
    for key, v in state.get("variables", {}).items():
        if data.get(key) == v:
            continue
        if isinstance(v, list) and len(v) and not isinstance(v[0], list):
            if not values:
                values = v[:5] + ["…"] if len(v) > 6 else v
                break
            continue
        if isinstance(v, (str, int, float)):
            label = f"{key}={json.dumps(v) if isinstance(v, bool) else v}"
            if len(label) <= 10:
                values.append(label)
    if values:
        return {"kind": "tiles", "values": values[:3] if isinstance(values[0], str) else values, "badge": badge}


def extension_preview(problem, frames):
    data, number = problem["defaultInput"], problem["number"]
    state = frames[1]["state"]
    if problem["topic"] == "graph":
        if number == 2192:
            # Show the first vertex with several known ancestors.
            state = next((f["state"] for f in frames[1:]
                          if len(f["state"].get("variables", {}).get("ans[v]", [])) > 1), state)
        diagram = lesson_network(number, data, state)
        if diagram:
            return diagram
    if number == 498:
        return matrix(data["mat"], frames[2]["state"].get("cell"))
    if number == 720:
        return matrix(data["words"])
    if number == 1926:
        return matrix(data["maze"], data["entrance"])
    if number == 1760:
        return {"kind": "tiles", "values": data["nums"], "badge": f"最多 {data['maxOperations']} 次"}
    if "ops" in data:
        return
    if len(data) == 2 and all(isinstance(v, str) and 0 < len(v) <= 6 for v in data.values()):
        return matrix(list(data.values()))
    sequences = [data[p["name"]] for p in problem["parameters"] if p["goType"] == "[]int"]
    if len(sequences) >= 2 and all(sequences):
        return matrix(sequences)
    if all(isinstance(v, (int, float)) for v in data.values()):
        return scalar_preview(problem, state)


def preview(problem, frames):
    data = problem["defaultInput"]
    state = frames[1]["state"]
    slug = problem["id"]
    variables = state.get("variables", {})
    if problem["order"] >= 10000:
        extra = extension_preview(problem, frames)
        if extra:
            return extra
    for param in problem["parameters"]:
        if param["goType"] == "*TreeNode" and data[param["name"]]:
            return tree(data[param["name"]], variables.get("value"))

    if problem["topic"] == "linked-list" or "head" in data:
        if "lists" in data:
            return {"kind": "chain", "rows": data["lists"][:3]}
        if "prefixA" in data:
            return {"kind": "chain", "rows": [
                data["prefixA"] + data["shared"], data["prefixB"] + data["shared"]]}
        rows = [data[k] for k in ("head", "values", "l1", "l2", "list1", "list2") if k in data]
        if slug == "odd-even-list":
            split = frames[2]["state"]
            return {"kind": "chain", "rows": [split["array"], split["auxiliary"]]}
        indices = [i for i in state.get("pointers", {}).values() if 0 <= i < len(rows[0])]
        if slug == "reverse-linked-list-ii":
            indices = list(range(data["left"]-1, data["right"]))
        if slug == "reverse-nodes-in-k-group":
            indices = list(range(data["k"]))
        if slug == "rotate-list":
            indices = list(range(len(rows[0])-variables["shift"], len(rows[0])))
        return {"kind": "chain", "rows": [row[:6] if len(row) <= 6 else row[:5]+["…"] for row in rows],
                "cycle": data.get("pos", -1), "active": indices or [0]}

    if problem["visualization"] == "graph":
        diagram = graph(data, state)
        if diagram:
            return diagram
    if slug in ("n-queens", "n-queens-ii"):
        size = data["n"]
        return matrix([["Q" if j == col else "" for j in range(size)]
                       for col in (state["path"] + [-1]*size)[:size]], [0, state["path"][0]])
    if slug == "pascal-triangle":
        return matrix(frames[3]["state"]["matrix"])
    if slug == "max-area-of-island":
        state = frames[2]["state"]
        return matrix(state["matrix"], state["cell"])
    for key in ("board", "grid", "matrix", "image", "mat", "triangle", "envelopes", "points"):
        if key in data:
            return matrix(data[key], state.get("cell") if state.get("matrix") == data[key] else None)
    if state.get("matrix"):
        return matrix(state["matrix"], state.get("cell"))

    if "ops" in data:
        return {"kind": "tiles", "values": data["ops"][:3], "active": [0]}
    if "beginWord" in data:
        return {"kind": "tiles", "values": [data["beginWord"], "…", data["endWord"]], "active": [0]}
    if "deadends" in data:
        return {"kind": "tiles", "values": list(data["target"]), "badge": "target"}
    if "version1" in data:
        return {"kind": "tiles", "values": [data["version1"], data["version2"]]}
    if slug in ("add-binary", "median-of-two-sorted-arrays", "valid-anagram", "multiply-strings"):
        return matrix([list(value) for value in data.values()])
    if slug == "generate-parentheses":
        return {"kind": "tiles", "values": frames[3]["state"]["path"], "badge": "n = "+str(data["n"])}
    if slug in ("perfect-square", "sqrt-integer"):
        return {"kind": "tiles", "values": [f"mid={variables['mid']}", f"R={variables['right']}"],
                "badge": "x = "+str(next(iter(data.values())))}
    if slug in ("reverse-integer", "palindrome-number"):
        return {"kind": "tiles", "values": list(str(data["x"])), "active": [len(str(data["x"]))-1]}
    if slug in ("count-primes", "happy-number", "power-of-three", "factorial-trailing-zeroes"):
        keys = {"count-primes": "prime", "happy-number": "next", "power-of-three": "remaining",
                "factorial-trailing-zeroes": "thisLayer"}
        return {"kind": "tiles", "values": [f"n={data['n']}", "→", variables[keys[slug]]], "active": [2]}

    values = state.get("array") or []
    if len(values) < 2:
        values = next((list(v) for v in data.values() if isinstance(v, (str, list)) and len(v) > 1), [])
    if not values:
        return {"kind": "tiles", "values": [f"{key}={value}" for key, value in data.items()]}
    if isinstance(values[0], list):
        return matrix(values)

    show_bars = any(key in data for key in ("prices", "heights", "height", "temperatures", "piles"))
    show_bars |= slug in ("find-peak", "sort-an-array", "kth-largest-element-in-an-array")
    bars = show_bars and all(isinstance(v, int) and v >= 0 for v in values)
    markers = state.get("pointers", {})
    indices = state.get("active") or list(markers.values())
    if problem["topic"] == "bit" and len(values) == 32:
        if slug == "reverse-bits":
            values = list(f"{data['n']:032b}")
        values = ["…"] + values[-6:]
        indices = [i-25 for i in indices if i > 25] or [6]
    limit = 9 if bars else (4 if max(len(str(v)) for v in values) > 3 else 7)
    excerpt = values if len(values) <= limit else values[:limit-1] + ["…"]
    item = {"kind": "bars" if bars else "tiles", "values": excerpt}
    active = sorted({i for i in indices if 0 <= i < len(excerpt) and excerpt[i] != "…"})
    if active:
        item["active"] = active
    if "currentEnd" in variables:
        item["badge"] = f"end = {variables['currentEnd']}"
    for key in ("target", "amount", "k", "n", "x"):
        value = data.get(key)
        if isinstance(value, (int, str)) and len(str(value)) < 9:
            item["badge"] = f"{key} = {value}"
            break
    if problem["order"] >= 10000 and not bars:
        if "first" in data or ("encoded" in data and "first" in variables):
            item["badge"] = f"首项 = {data.get('first', variables.get('first'))}"
        elif "totalTrips" in data:
            item["badge"] = f"目标 {data['totalTrips']} 趟"
        elif problem["number"] == 1798:
            item["badge"] = f"可达 0~{variables['reach']}"
        elif problem["number"] == 1313:
            item["badge"] = "次数 · 数值"
        elif problem["number"] in (2044, 2568):
            item["badge"] = "按位或"
        elif problem["number"] == 1863:
            item["badge"] = "子集异或"
    return item


def main():
    covers = {}
    for path in sorted((ROOT / "content/problems").glob("*.json")):
        problem = json.loads(path.read_text(encoding="utf-8"))
        frames = json.loads((TRACES / path.name).read_text(encoding="utf-8"))["frames"]
        item = preview(problem, frames)
        values = item.get("values") or [v for row in item["rows"] for v in row]
        if not values or not all(isinstance(v, (str, int, float, type(None))) for v in values):
            raise ValueError(f"Invalid preview for {path.stem}: {item}")
        item["description"] = problem["description"].split("\n")[0]
        covers[problem["id"]] = item
    if not covers:
        raise ValueError("No lesson inputs found")
    OUTPUT.write_text(json.dumps(covers, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(len(covers), Counter(item["kind"] for item in covers.values()))


if __name__ == "__main__":
    main()
