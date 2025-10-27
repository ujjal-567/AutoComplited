# backend/trie_backend.py
from flask import Flask, request, jsonify
import threading
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

class TrieNode:
    __slots__ = ("children", "end")
    def __init__(self):
        self.children = {}
        self.end = False

class Trie:
    def __init__(self):
        self.root = TrieNode()
    
    def insert(self, word):
        node = self.root
        for ch in word:
            if ch not in node.children:
                node.children[ch] = TrieNode()
            node = node.children[ch]
        node.end = True
    
    def _collect(self, node, prefix, results, limit):
        if len(results) >= limit:
            return
        if node.end:
            results.append(prefix)
        for ch in sorted(node.children.keys()):
            if len(results) >= limit:
                break
            self._collect(node.children[ch], prefix + ch, results, limit)
    
    def autocomplete(self, prefix, limit=10):
        node = self.root
        for ch in prefix:
            if ch not in node.children:
                return []
            node = node.children[ch]
        results = []
        self._collect(node, prefix, results, limit)
        return results


trie = Trie()

def load_dictionary(path="dictionary.txt"):
    print("Loading dictionary...")
    count = 0
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            w = line.strip().lower()
            if w:
                trie.insert(w)
                count += 1
    print(f"✅ Loaded {count} words into Trie.")


# Load dictionary in background so API starts fast
t = threading.Thread(target=load_dictionary, daemon=True)
t.start()


@app.route("/autocomplete")
def autocomplete():
    q = request.args.get("q", "").strip().lower()
    limit = int(request.args.get("limit", 10))
    if not q:
        return jsonify([])
    return jsonify(trie.autocomplete(q, limit))


if __name__ == "__main__":
    app.run(port=5000, debug=True)
