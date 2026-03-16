#!/usr/bin/env python3
"""Bloom filter for probabilistic set membership."""
import hashlib, math, argparse, json, os, sys
class BloomFilter:
    def __init__(self, capacity=1000, error_rate=0.01):
        self.size = int(-capacity * math.log(error_rate) / (math.log(2)**2))
        self.hashes = int(self.size / capacity * math.log(2))
        self.bits = [0] * self.size
        self.count = 0
    def _positions(self, item):
        positions = []
        for i in range(self.hashes):
            h = int(hashlib.sha256(f"{i}:{item}".encode()).hexdigest(), 16)
            positions.append(h % self.size)
        return positions
    def add(self, item):
        for p in self._positions(item): self.bits[p] = 1
        self.count += 1
    def check(self, item): return all(self.bits[p] for p in self._positions(item))
    def to_dict(self): return {"size": self.size, "hashes": self.hashes, "bits": self.bits, "count": self.count}
    @classmethod
    def from_dict(cls, d):
        bf = cls.__new__(cls); bf.size = d["size"]; bf.hashes = d["hashes"]; bf.bits = d["bits"]; bf.count = d["count"]; return bf
def main():
    p = argparse.ArgumentParser(); p.add_argument("--db", default="bloom.json")
    sub = p.add_subparsers(dest="cmd")
    a = sub.add_parser("add"); a.add_argument("items", nargs="+")
    a = sub.add_parser("check"); a.add_argument("items", nargs="+")
    sub.add_parser("info")
    a = sub.add_parser("create"); a.add_argument("-c", "--capacity", type=int, default=1000); a.add_argument("-e", "--error-rate", type=float, default=0.01)
    args = p.parse_args()
    if args.cmd == "create":
        bf = BloomFilter(args.capacity, args.error_rate); json.dump(bf.to_dict(), open(args.db, "w"))
        print(f"Created: {bf.size} bits, {bf.hashes} hashes")
    else:
        bf = BloomFilter.from_dict(json.load(open(args.db))) if os.path.exists(args.db) else BloomFilter()
        if args.cmd == "add":
            for item in args.items: bf.add(item)
            json.dump(bf.to_dict(), open(args.db, "w")); print(f"Added {len(args.items)} items")
        elif args.cmd == "check":
            for item in args.items: print(f"{item}: {'maybe' if bf.check(item) else 'no'}")
        elif args.cmd == "info": print(f"Size: {bf.size} bits, Hashes: {bf.hashes}, Items: {bf.count}")
if __name__ == "__main__": main()
