# Licence

**The proxy is free software under the Apache License 2.0.** You may use, change and share it, also in a product, when you keep the notices. Copyright 2026 Incubaid NV, Belgium.

## What is inside from others

The program is one file, and the compiler puts parts of Blood in it: the standard library, SQL and HTTP. These are made by Anomaly, under the MIT License. Some parts of Blood come from other projects:

| From | For | Licence |
|---|---|---|
| Brotli | the word list of the packing | MIT |
| Zstandard, libdeflate | how gzip looks for repeats | BSD, MIT |
| FDLIBM, Żmij, Dragonbox | mathematics, and writing numbers | notices of Sun, MIT, Apache 2.0 with LLVM exception |
| Unicode | capitals and small letters | Unicode License V3 |

**The TLS is AWS-LC**, a library in C by Amazon, under the Apache License 2.0 and the ISC License, with parts of OpenSSL and BoringSSL. It is in the program itself; nothing of it is taken from the system. The other cryptography, such as reading the keys and signing for Let's Encrypt, is written in Blood by Anomaly, and is MIT. The database is not the C code of SQLite either, but an engine in Blood that reads and writes the same files.

All of these go together with Apache 2.0. Their texts are in `THIRD_PARTY.md` in the repo. **Who passes the program on, passes that file on too.**

Pebble, which the certificate test uses, is fetched when the test runs. It is not in the repo or in the program.

The source is at [forge.ourworld.tf/blood_code/blood_proxy](https://forge.ourworld.tf/blood_code/blood_proxy).
