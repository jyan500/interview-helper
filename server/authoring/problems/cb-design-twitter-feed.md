# Reference brief — cb-design-twitter-feed: "Design a Simple Social Feed"

## What this question is really testing
Can the candidate store per-user timelines with timestamps and merge the most recent 10 across followed users with a heap.

## Concept anchors (demonstrated capability, not keywords)
- **Stores each user's tweets with a global timestamp.**
- **Builds the feed by merging** the latest tweets of the user and followees with a heap (k-way merge), taking 10.
- **Handles self-follow and unfollow edge cases.**
- **Discusses complexity** (O(F log F) per feed for F followees) and fan-out-on-write alternatives.

## Tiered gradation (this is the 1–5 scale — read it, don't invent one)
- **Bad (1–2):** scans every tweet ever posted for each feed; includes unfollowed users; ignores self.
- **Good (3–4):** a correct design with a heap or sorting.
- **Great (5):** the k-way merge design plus the push/pull (fan-out) trade-off.

## Brute-force approach
Scan all tweets in reverse for each feed: O(total tweets).

## Optimal approach
Per-user lists plus a heap merge of the recent tweets. O(F log F) per feed.

## Edge cases a strong answer handles
Unfollowing someone not followed; following yourself; fewer than 10 tweets.

## Leveling bands
- **Entry:** a working design.
- **Mid:** the heap-merge design unaided.
- **Senior:** all of Mid plus scaling discussion.
