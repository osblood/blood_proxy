## How it is measured, and what it does not say

- **The same for both.** Two containers of one image, each with one proxy, on the same two cores of 16. The program that asks and the web server behind it have cores of their own. Rust and Blood take turns, so that other work on the machine hits both.
- **The machine had much other work.** So requests per second go up and down, up to a factor of three between runs. Processor time does not, and says which one is cheaper. On a quiet machine both give more requests per second.
- **The Rust program is made to be small, not fast:** its release build has `opt-level = "z"`. With `opt-level = 3` it would be faster. How much was not measured, for that is another program than the one in use.
- **gzip is not the same work.** Rust packs 20 kB to 3.4 kB, Blood to 4.8 kB in much less time. Over a slow line the smaller one can arrive earlier.
- **The router is the slow part of a call.** So a visitor gains least `through the router`: 1.2 to 1.8 times in two measurements, though the proxy itself does a quarter of the work.
- **Both open a new connection to the service for each request.** Keeping them open would help both.
- **The log makes no difference.** Rust with its log off gives the same numbers.
- **Blood takes more memory after big files:** each of its 128 workers keeps the memory that it used once. It does not grow after that.
- **Not measured:** TLS, HTTP/2 and Mycelium, and visitors who are far away.
