# Changelog

## [1.6.1](https://github.com/opencadc/canfar/compare/v1.6.0...v1.6.1) (2026-12-26)


### Bug Fixes

* **auth:** keep what other programs save during a login or a refresh ([81b7633](https://github.com/opencadc/canfar/commit/81b7633574a02067b8f6b85d37b624ce0879c64e))
* **ci:** start the live tests again, and show why a launch is refused ([27f0b47](https://github.com/opencadc/canfar/commit/27f0b47aabda496ee8018795960154b9a43c86ec))
* **client:** keep the token out of error texts ([8f1bc12](https://github.com/opencadc/canfar/commit/8f1bc1233d77592114c9d03b14974b33742504ab))
* **cli:** exit with 1 when renew cannot send its requests ([ae11122](https://github.com/opencadc/canfar/commit/ae111224c02edcd7300ca94f2102e924e4456b62))
* **cli:** explain a missing server and an unreadable reply in one line ([1c7fbb1](https://github.com/opencadc/canfar/commit/1c7fbb13ad12f49af2df3e4003d67c51d49f9494))
* **cli:** explain invalid settings and launch options in one line each ([f891fda](https://github.com/opencadc/canfar/commit/f891fda23fdee73f4da45b79e575d7b4c7f4e3d9))
* **cli:** print logs as they are and short errors for failed requests ([2cc8e0a](https://github.com/opencadc/canfar/commit/2cc8e0a174f29180ba6d869ced28d7ab90a584f2))
* **cli:** prune Completed Sessions by default ([9bbbfaf](https://github.com/opencadc/canfar/commit/9bbbfaf033e6cb18ab3a1213fef38ec8196a8d87))
* **cli:** report Sessions that delete and prune could not delete ([9d662c3](https://github.com/opencadc/canfar/commit/9d662c30137d47d9683ea4f2177c47548ee287c3))
* **config:** report bad settings in one line ([704617d](https://github.com/opencadc/canfar/commit/704617d1b969cd468082a78fb4a54bfa38a3ce85))
* **docker:** install the library versions from the lock file ([0e3696a](https://github.com/opencadc/canfar/commit/0e3696a5f56390aab06a57ca0c35fd0dc9e49b02))
* **docker:** stop checking the container's health every second ([9c5ca89](https://github.com/opencadc/canfar/commit/9c5ca89dc70039a71c4e907c94ca7a5da04e24e7))
* keep newer settings when an OIDC token is refreshed ([a570ec7](https://github.com/opencadc/canfar/commit/a570ec71ebf932745a93a869901b1f0f84958cb9))
* keep query values out of debug logs ([2291ce5](https://github.com/opencadc/canfar/commit/2291ce581d1b5ca24a5ed7cdc5b6a8121745cbc2))
* let programs share a login whose refresh token changes ([8640c44](https://github.com/opencadc/canfar/commit/8640c448d0eca916cf34f058631aa08a75e6ed63))
* make Overview use the given transport and the right address ([4cbe2b0](https://github.com/opencadc/canfar/commit/4cbe2b01828456f27bb9a15693441b0f7ff27335))
* make the certificate file private before writing the key ([7e60cd5](https://github.com/opencadc/canfar/commit/7e60cd50c55c1b38d75f3b4a1518d4e0fecbd8cf))
* **models:** check a launch request after each assignment ([cc5f412](https://github.com/opencadc/canfar/commit/cc5f4122bdf2c89966907c3d8f1cd70e6ed948e7))
* raise unexpected errors from AsyncSession ([294b6b8](https://github.com/opencadc/canfar/commit/294b6b850992eff40a02b452e7f2131660763baf))
* **server:** send CANFAR_TOKEN only to the address in CANFAR_URL ([e8a320b](https://github.com/opencadc/canfar/commit/e8a320b1bdc6020f8d7383d5c790a80471a9118f))


### Documentation

* add reference pages for login, servers, storage and errors ([f2131d6](https://github.com/opencadc/canfar/commit/f2131d68c83869a2fd1d937aced70ad71e2d1d65))
* add the data models to the API reference ([5c6b891](https://github.com/opencadc/canfar/commit/5c6b89188df9a1b2f688d85e9d6d7f9462e794e0))
* **alma:** shorten the ALMA and CASA guides ([a654416](https://github.com/opencadc/canfar/commit/a654416e8ac73172cb5772b3271a6f691d3e0f46))
* answer what test readers could not find in the reference ([ea087f4](https://github.com/opencadc/canfar/commit/ea087f4000ea16ed4a6e4c5693cfb090833e0958))
* **api:** say when to use each class and what it returns ([7a9a3f7](https://github.com/opencadc/canfar/commit/7a9a3f76c8d83024726dedc5be00fba80d44b727))
* **api:** say which replicas get REPLICA_ID, and what renew does ([34ca6a4](https://github.com/opencadc/canfar/commit/34ca6a423fea3053d9d261bc1f632c67c0050680))
* **cli:** a private launch without a credential does not run ([5dc0fd0](https://github.com/opencadc/canfar/commit/5dc0fd0d3cc9a01fcc42a9911b7db6801b90e325))
* **cli:** drop a stale description of the boundary errors ([79b58ab](https://github.com/opencadc/canfar/commit/79b58ab31dd449818c0e608365193f51fb269cc8))
* **client:** order the upgrade steps by version ([d9f88ed](https://github.com/opencadc/canfar/commit/d9f88ed0e29cbaeef35149bc6cdc34a769a11d20))
* **client:** rewrite the start pages and guides of the client ([39f9a1d](https://github.com/opencadc/canfar/commit/39f9a1daee0d9b128ef3501eb2706d62410e49b2))
* **cli:** make the command reference match the code ([43cb928](https://github.com/opencadc/canfar/commit/43cb928021e0aad3a126b2823bb59384c29ea6ea))
* **cli:** say that renew works for every kind of Session ([e498053](https://github.com/opencadc/canfar/commit/e49805356719d255488e1861fb58bff0d79a0c72))
* **cli:** write the help texts in plain, active sentences ([6bdd5bc](https://github.com/opencadc/canfar/commit/6bdd5bc345d7355c6235f93799f0eda435113600))
* **contributing:** add the rules for labels, links and pictures ([e6277a3](https://github.com/opencadc/canfar/commit/e6277a3467a848136e667eca00df47166cb8f220))
* correct statements that a last review disproved ([3abf5f0](https://github.com/opencadc/canfar/commit/3abf5f09cb1fefad5fe991f1aeb6e5ad32ffddbd))
* correct the pages about the project ([aa6d2fd](https://github.com/opencadc/canfar/commit/aa6d2fdb7ecdbd1f2fd393841a1272980e3c9201))
* describe every method of the clients ([1f585b4](https://github.com/opencadc/canfar/commit/1f585b4b722836fda5c88c34d9b4da17fe8477bd))
* describe the corrected errors, variables and certificate expiry ([d8eca25](https://github.com/opencadc/canfar/commit/d8eca2552ef2fb4a89c916c6ed03a74f138b6484))
* explain the first CADC login, Server addresses and acronyms ([a7bb0fd](https://github.com/opencadc/canfar/commit/a7bb0fd0999a054516f4f938cbdc1b9268d319bc))
* explain to contributors where the API reference comes from ([e377f36](https://github.com/opencadc/canfar/commit/e377f36fb190f1224b77e9968563931ff657c130))
* give every page its own description ([0a0c9b8](https://github.com/opencadc/canfar/commit/0a0c9b890dbb31dd45d16d809e781e0b44a37d2d))
* give every page its own title ([e8906e8](https://github.com/opencadc/canfar/commit/e8906e8c4501c4f27bf8d7281ea90dacdf90b82f))
* give the entries of the sidebars an icon ([d8b871e](https://github.com/opencadc/canfar/commit/d8b871ed520c1691f52e1c5b80976208ad3357ac))
* give the site a landing page, cards and the colours of the logo ([7489f34](https://github.com/opencadc/canfar/commit/7489f34f8b52c5f9afb1aa8d3d96c0d19d00a279))
* keep the dates of pages that only got a description ([7952d50](https://github.com/opencadc/canfar/commit/7952d5028c8fc7b688b2a46913511f6cdaf9f355))
* keep the dates of pages that only got a title ([19dba49](https://github.com/opencadc/canfar/commit/19dba490c2a82675b7e242f9c3cdae58f2887477))
* keep the dates of pages that only got an icon ([aaa8ea3](https://github.com/opencadc/canfar/commit/aaa8ea3ebab687b8656be29cedc9a58b96fab1bd))
* let a strict build pass with a page that is not committed yet ([a3b75b5](https://github.com/opencadc/canfar/commit/a3b75b5e983584abf95109ba11bc54d92c15fd7e))
* order the menu by task, and add two pages ([211c1db](https://github.com/opencadc/canfar/commit/211c1db7e92d2ca2a4fdea233a7752e34383876f))
* **platform:** find a problem by its symptom ([3a79743](https://github.com/opencadc/canfar/commit/3a79743af0dc1d9c4ba400fc637a67343359556e))
* **platform:** rewrite the pages on images and CVMFS ([a9a91cd](https://github.com/opencadc/canfar/commit/a9a91cdc3e931b9f7ef1956343ec9e852e890629))
* **platform:** rewrite the pages on Sessions ([f2356a4](https://github.com/opencadc/canfar/commit/f2356a4250870c4c1a90fd4585e2a6997b070f47))
* **platform:** rewrite the start pages ([7c219c4](https://github.com/opencadc/canfar/commit/7c219c4698fef5e8f2bde0e380fc82f8f3232d90))
* **releases:** use the same layout as the other pages ([59f1b22](https://github.com/opencadc/canfar/commit/59f1b2273d8cc1cd9a5c3ce4ac6e3d92cb598d8e))
* repair broken lists, double titles and lines that were cut off ([dfb0d9f](https://github.com/opencadc/canfar/commit/dfb0d9f0f5de5a1ffb7fca046c573985aeee193a))
* rewrite the pages for contributors ([5fc3c0d](https://github.com/opencadc/canfar/commit/5fc3c0debee5c949128cce86ea6ce3d773a7f4f5))
* say that info, open and events now report a missing Server ([6f08c84](https://github.com/opencadc/canfar/commit/6f08c848abe4d43d4e4013a7291f39dd809b66d4))
* say which logging level shows verbose output ([f9dc0d7](https://github.com/opencadc/canfar/commit/f9dc0d7ffd41f7eafd89a5d2fd4329c8d1bc9f7b))
* **sessions:** teach headless Sessions step by step ([81cf8de](https://github.com/opencadc/canfar/commit/81cf8dea1c520f8e989f94a529b391d6acd2ba43))
* shorten internal docstrings ([271166a](https://github.com/opencadc/canfar/commit/271166a3fc2a57dd3958ba7ef274a90fd440a3b7))
* shorten the menu and give the client one start page ([0fcb25a](https://github.com/opencadc/canfar/commit/0fcb25af00733d2355081b64baeaa507e6a41a46))
* show signatures, parameters and settings in the API reference ([0b4678b](https://github.com/opencadc/canfar/commit/0b4678bdd4d61f70159506500ed602b7e907b142))
* show the loading bar, and make the tab marker easier to see ([091c67d](https://github.com/opencadc/canfar/commit/091c67d8fcaea81050ae9615889f9c4a318bb744))
* **skill:** correct threads, statuses, and links ([d40e858](https://github.com/opencadc/canfar/commit/d40e858213da4dc99e17111bcd8802f8a2378af3))
* state each fact once and correct stale statements ([81e99d3](https://github.com/opencadc/canfar/commit/81e99d325c0c2f9955c401f4507b2a551dc1d93f))
* **storage:** give each storage task one page ([2b1d951](https://github.com/opencadc/canfar/commit/2b1d951019f0c3a2aba8bd4bcca7b683fac52c6e))
* **storage:** warn about files that a copy can miss ([1e4bebd](https://github.com/opencadc/canfar/commit/1e4bebd13f87733424d3f3f8d0b9d7f72ef66c51))
* **style:** show the copyright bar only at the bottom edge ([91a3154](https://github.com/opencadc/canfar/commit/91a31548f55a571e73c9283ac3415bb08ebc1603))
* use skaha/astroml:latest in every example ([02a33d4](https://github.com/opencadc/canfar/commit/02a33d44d0edf1c538594be785c83ad4f85d5e80))
* write the API reference in plain, active sentences ([73cb179](https://github.com/opencadc/canfar/commit/73cb1799508ca45c8fbf0819c6d1e45b64548648))
* write the internal docstrings in plain, active sentences ([c628992](https://github.com/opencadc/canfar/commit/c62899223f0f276253b0cac2c811d797044ba4f9))

## [1.6.0](https://github.com/opencadc/canfar/compare/v1.5.2...v1.6.0) (2026-11-30)


### Features

* **cli:** launch private images with a saved registry credential ([a17a394](https://github.com/opencadc/canfar/commit/a17a394096590cc3a7fb65c396e0aaf94c63f9bb))
* **cli:** load canfar.commands plugins on demand ([a909073](https://github.com/opencadc/canfar/commit/a9090737befe361818f09c1f5a18d89421d6ecd5))
* send private registry credentials only on session create ([fea8fcc](https://github.com/opencadc/canfar/commit/fea8fcc1823e3b3a6597263c3b6e9840a2493fad))


### Bug Fixes

* add deployments link to documentation ([942fa94](https://github.com/opencadc/canfar/commit/942fa942541a497e198c801aacdefcce6c08db97))
* add deployments link to documentation ([f9ceceb](https://github.com/opencadc/canfar/commit/f9ceceb08e7edd9f05fffc27361ce8218fdb1ee0))
* **cli:** name the create kind argument ([453fd24](https://github.com/opencadc/canfar/commit/453fd248a49f26a07d48c30fec75a5639c24d1c0))
* **cli:** narrow create resource ranges on Typer 0.29 ([cde7151](https://github.com/opencadc/canfar/commit/cde71511568a8792fef119c78e71bbfc7adb2c48))
* **cli:** narrow create resource ranges on Typer 0.29 ([a3dd74b](https://github.com/opencadc/canfar/commit/a3dd74bec90c4b10c140f9af924856464cded573)), closes [#375](https://github.com/opencadc/canfar/issues/375)
* **cli:** preserve lazy plugin loading and entry-point semantics ([a458a81](https://github.com/opencadc/canfar/commit/a458a81278afaadaf4e12bfe74db900501104b21))
* **cli:** require Typer 0.29 and drop Python 3.10 ([cfd1e3a](https://github.com/opencadc/canfar/commit/cfd1e3a835d6c1d7ef0b094104dcaccb4ca67b0a))
* keep local pytest green and install the contributor tools ([28ea286](https://github.com/opencadc/canfar/commit/28ea286dc1bc52e519693c2ace96bcbb732827ad))
* **sessions:** recheck the image when private is assigned ([faed575](https://github.com/opencadc/canfar/commit/faed575a3c008383135f29e111e6c5adcddc4ae4))
* **sessions:** require credentials for a private launch ([8e20d27](https://github.com/opencadc/canfar/commit/8e20d2755d0d88e61cd444fcfb1b0c5aca76475b))
* **sessions:** treat a missing registry credential as optional ([905c481](https://github.com/opencadc/canfar/commit/905c4819bd08021a96035ba4d4c3c58409085edb))
* simplify doc for deployment link ([0182821](https://github.com/opencadc/canfar/commit/01828215e7b56b05c7f2322ff8d35f107cf2bb45))
* **tests:** compare the login host instead of searching stdout ([b35f5bc](https://github.com/opencadc/canfar/commit/b35f5bcf329b8c0b6b26e7e170bdbe99d65b1779))
* **tests:** satisfy CI and pin the private-launch credential check ([dc119bb](https://github.com/opencadc/canfar/commit/dc119bbbf8a80b0395b0cfb751c65ad9155bd49e))


### Documentation

* **client:** align examples and release guidance with v1.5.2 ([dc1de74](https://github.com/opencadc/canfar/commit/dc1de74ed1d2996f57368c43e733b4f51c1cb17c))
* **cli:** explain installed extensions and their commands ([32f9201](https://github.com/opencadc/canfar/commit/32f92018895894e498c6b66a7590beefc1e532c6))

## [1.5.2](https://github.com/opencadc/canfar/compare/v1.5.1...v1.5.2) (2026-10-23)


### Bug Fixes

* **ci:** obtain the test certificate with canfar login ([ad53d00](https://github.com/opencadc/canfar/commit/ad53d00c7ba741b7717e90f6f40514f341eb84e2))
* **ci:** obtain the test certificate with canfar login ([5d4846e](https://github.com/opencadc/canfar/commit/5d4846e4983875d622f37fd157b85faa8672508f))
* **cli:** correct the vault path in data help ([6ea9a2d](https://github.com/opencadc/canfar/commit/6ea9a2da1f3b01f15db0923fa86a33500a360ca0))
* **cli:** correct the vault path in data help ([2b60ec0](https://github.com/opencadc/canfar/commit/2b60ec0c49a53005b514dc4ec85f020593f8e70d))


### Documentation

* **releases:** set the 2026.3 release date to October 23 ([792b8ae](https://github.com/opencadc/canfar/commit/792b8aecb5e1ed741a1746afc38f8118590f1010))
* **releases:** set the 2026.3 release date to October 23 ([7b3aaa0](https://github.com/opencadc/canfar/commit/7b3aaa058694874fa2d1cf5db90cb8f1c0dbb15e))
* tighten wording and remove AI style patterns across docs ([8c4404c](https://github.com/opencadc/canfar/commit/8c4404ce6679efcbc6da8ef5b5af113d0610ee70))
* tighten wording and remove AI style patterns across docs ([feeba25](https://github.com/opencadc/canfar/commit/feeba25a81e834970b6877692d0da23f04897321))

## [1.5.1](https://github.com/opencadc/canfar/compare/v1.5.0...v1.5.1) (2026-10-22)


### Bug Fixes

* **ci:** grant contents read to reusable container workflow callers ([b2ebc36](https://github.com/opencadc/canfar/commit/b2ebc36fe91aae5372265d85f0265fead9fc79e4))
* **ci:** remove edge container build and fix release build permissions ([b717167](https://github.com/opencadc/canfar/commit/b717167fc2a53f7b3c86d142d71ad048fba5b3cc))
* **deps:** added vosfs, fss-cli to pypi and updated lock file ([6889368](https://github.com/opencadc/canfar/commit/68893682bb5321b7b0c8a7434be2e06df483db70))
* **deps:** added vosfs, fss-cli to pypi and updated lock file ([9fadc17](https://github.com/opencadc/canfar/commit/9fadc174600942add827024464679b752a964817))


### Documentation

* update for versions ([eaa6d8e](https://github.com/opencadc/canfar/commit/eaa6d8e5c7ca495c8e47db8efddaebe967a0c418))
* update for versions ([fb51bbd](https://github.com/opencadc/canfar/commit/fb51bbd5398835742f385a77a8c72b79876e3b4e))

## [1.5.0](https://github.com/opencadc/canfar/compare/v1.4.1...v1.5.0) (2026-10-20)


### Features

* add Science Platform agent skills ([4b5341d](https://github.com/opencadc/canfar/commit/4b5341d62fff8dee9ccb8f57a769ef78091dc847))
* **auth:** expose native OIDC device login APIs ([11a04be](https://github.com/opencadc/canfar/commit/11a04bec3ca1a4578a8a5855442cc2170544fcb4))
* **auth:** expose native OIDC device login APIs ([d6f6ce9](https://github.com/opencadc/canfar/commit/d6f6ce942753dd30dfeb24d37616cd551e4c2e78))
* **auth:** return boolean and print status in python login ([5de1409](https://github.com/opencadc/canfar/commit/5de140932bbde4e974be9ec50bd8f91c6918d228))
* **client:** log HTTP URL and status at debug level ([1bda687](https://github.com/opencadc/canfar/commit/1bda687c3580c02667605913dcf00c93ce434759))
* **client:** log HTTP URL and status at debug level ([2168d34](https://github.com/opencadc/canfar/commit/2168d34a175d3b6b8db4c3d5d16575e4417403f1))
* **cli:** make create a domain request adapter ([#194](https://github.com/opencadc/canfar/issues/194)) ([3595f5c](https://github.com/opencadc/canfar/commit/3595f5cd72f4bb9e343c9d479dc3a328c258f8e1))
* **cli:** print only the summary when discovery finds one server ([6fa2014](https://github.com/opencadc/canfar/commit/6fa20145012711c3d0fb8f2ce2f90280945fdad1))
* **cli:** replace machine flags with output option ([d892270](https://github.com/opencadc/canfar/commit/d8922703ba53b8e2d824cb2d213c8d0dbcadc872))
* **cli:** replace machine flags with output option ([d379038](https://github.com/opencadc/canfar/commit/d37903875e2c0161c702de0ff6d69d6c1a0d3f22))
* **cli:** show server limits and discovery progress, address user feedback ([98998cf](https://github.com/opencadc/canfar/commit/98998cf42e06d410005f531f330996486e8b031f))
* **cli:** show server limits and discovery progress, address user feedback ([f67b3ac](https://github.com/opencadc/canfar/commit/f67b3acad97a7fbd04c44e4436f1394618f612ac))
* **config:** add bound configuration editor ([7e7aac4](https://github.com/opencadc/canfar/commit/7e7aac4995fc88dea6b4819734feaf858eee296f))
* **config:** add named VOSpace services ([d699d79](https://github.com/opencadc/canfar/commit/d699d794a789a9c6633cb4bdc84cb0e08ccb4dc9))
* **config:** add named VOSpace services ([1271ff8](https://github.com/opencadc/canfar/commit/1271ff8e400983b2ab643fb5269a311440b557cb))
* **config:** establish bound Configuration editor ([06a5045](https://github.com/opencadc/canfar/commit/06a50458d2ba6d086978112e61a30cd0a9fd1d93))
* **data:** embed upstream fsspec commands ([e45debe](https://github.com/opencadc/canfar/commit/e45debe4a03ba5da893ee4b0ebaf9be4ba07f0b1))
* **data:** embed upstream fsspec commands ([7193c69](https://github.com/opencadc/canfar/commit/7193c6958b74c4b9135ee9d28f544f0b841d2cde))
* **data:** integrate vosfs data commands ([5f95cfe](https://github.com/opencadc/canfar/commit/5f95cfe72ae0852b20414ea1ebcf7d576cd41f65))
* **discovery:** discover primary VOSpace services ([5ce4e6f](https://github.com/opencadc/canfar/commit/5ce4e6ff504303a7ec4a87d9ffce859603e40744))
* **discovery:** discover primary VOSpace services ([d69de91](https://github.com/opencadc/canfar/commit/d69de914eeeb26ebbce524f6ecedee2284ee92d8))
* **docs:** publish llms.txt and Markdown sources for coding agents ([59a7525](https://github.com/opencadc/canfar/commit/59a752560cb6934d6bd77369a1102d6cd26ea7cb))
* **docs:** redesign landing page and embed acknowledgement ([8c5acda](https://github.com/opencadc/canfar/commit/8c5acda4e6e126d7ce1a7980faa79a1750f83e45))
* **logging:** add opt-in OTLP export ([#191](https://github.com/opencadc/canfar/issues/191)) ([6ae2025](https://github.com/opencadc/canfar/commit/6ae202546bb016237c521cbf8abd46cf616fef17))
* **logging:** add rotating JSONL file sink ([#192](https://github.com/opencadc/canfar/issues/192)) ([7a5bca7](https://github.com/opencadc/canfar/commit/7a5bca78729fc26863b78aab5a8a5971fd52caf9))
* **logging:** add secret-safe HTTPX tracing ([#188](https://github.com/opencadc/canfar/issues/188)) ([08df4f1](https://github.com/opencadc/canfar/commit/08df4f1f1986b229b73f3e413a4944639e8690e7))
* **maintainability:** integrate platform session and logging contracts ([#156](https://github.com/opencadc/canfar/issues/156)) ([81da64c](https://github.com/opencadc/canfar/commit/81da64c02212e45dfc9f9ba165ce8e10e7b60397))
* **maintainability:** systematic improvements ([5d8e2e6](https://github.com/opencadc/canfar/commit/5d8e2e663f9cb97da15cadd833f55a627e8f92a7))
* **presentation:** added presentation for canfar data cli ([d91582b](https://github.com/opencadc/canfar/commit/d91582b87ec155c63dadf8e8f999deff5d45314e))
* **sessions:** add renew, errors policy, and shared transport ([f9a225f](https://github.com/opencadc/canfar/commit/f9a225fa87c5de573a7d461c2d0cf93f46cc87ac))
* **sessions:** renew, errors policy, and shared transport ([8dadc5f](https://github.com/opencadc/canfar/commit/8dadc5f79ea6242f801ffcba4143a26f3b5048cc))
* **skills:** add CANFAR science workflow guidance ([a3f3a81](https://github.com/opencadc/canfar/commit/a3f3a81671bd0bee5250d295f49c45f7b13461cb))
* **skills:** consolidate platform skills into one tested canfar skill ([970f0e8](https://github.com/opencadc/canfar/commit/970f0e8beed757192dc66c376d4633bca8f54b22))
* **skills:** publish one tested canfar skill, synced with the CLI and docs ([3e79eb3](https://github.com/opencadc/canfar/commit/3e79eb3d50c661e0e2321cfa1e6ffcc56743e017))
* **storage:** expose Storage Identifiers as importable filesystems ([239861d](https://github.com/opencadc/canfar/commit/239861dcd5f93a2a7b37a4e610f2522d4c2b17b7))
* **storage:** map arc and vault VOSpace Services for CADC ([fe175f6](https://github.com/opencadc/canfar/commit/fe175f646745596a40c7a3179e5832de6cdff329))
* **storage:** materialize authenticated vosfs sources ([8ecdabe](https://github.com/opencadc/canfar/commit/8ecdabedca9d479640abe34f3b46196b33b0a316))
* **storage:** materialize authenticated vosfs sources ([639c245](https://github.com/opencadc/canfar/commit/639c245d1ba52d352dc6a787ac79310721e6ba29))


### Bug Fixes

* address wave 3 review findings ([88fa9d8](https://github.com/opencadc/canfar/commit/88fa9d8631932f6298c7546ec80cb39a03d7474d))
* **agents:** updated core description ([2ef3a00](https://github.com/opencadc/canfar/commit/2ef3a00cb81a1a93566d3d1fd424bac59cd39610))
* **auth:** accept omitted device refresh tokens ([#180](https://github.com/opencadc/canfar/issues/180)) ([247600a](https://github.com/opencadc/canfar/commit/247600a143bdeb86c515a4bf453869d72883377a))
* **auth:** handle OIDC credential expiry and reauthentication ([ff47016](https://github.com/opencadc/canfar/commit/ff47016f7514477903dd21c592dcdbf06f6671d4))
* **auth:** increase login timeout default to 10 seconds ([#156](https://github.com/opencadc/canfar/issues/156)) ([6b637a1](https://github.com/opencadc/canfar/commit/6b637a1eff43bcc75ffef117e8493023cb65b6e3))
* **auth:** keep malformed device-token bodies distinct from server errors ([42dcef6](https://github.com/opencadc/canfar/commit/42dcef660ff20353e6e14835b41ba3783beb359a))
* **auth:** reuse valid CADC proxy certificates ([cb36468](https://github.com/opencadc/canfar/commit/cb36468a2102126c7b600c230e9b8686e50a5dbf))
* **auth:** wrap config save OSError during OIDC refresh ([80ee986](https://github.com/opencadc/canfar/commit/80ee986df42da751963b0cf8c4de557d661d3e3a))
* **ci:** address Wave 0 review findings ([31bcb06](https://github.com/opencadc/canfar/commit/31bcb06726d4a0d69571c49527547b3dd4c92126))
* **ci:** fail closed on missing test credentials ([cf1b3fb](https://github.com/opencadc/canfar/commit/cf1b3fb4bd5dea372ac50880afda80d2f4836730))
* **ci:** resolve CodeQL and github-code-quality findings ([cadb28e](https://github.com/opencadc/canfar/commit/cadb28e40fbd62ae9b541eb96331bdd4058736a7))
* **ci:** secure merged full test workflow ([687545f](https://github.com/opencadc/canfar/commit/687545f98f63e92c090b021dd24f6a69386cc43e))
* **ci:** stabilize CLI and discovery tests under CI terminals ([649e331](https://github.com/opencadc/canfar/commit/649e331b3f59f4f905c77b95daa1b4c8f419848f))
* **ci:** support pinned ty checks ([92b5535](https://github.com/opencadc/canfar/commit/92b5535d521b29ec486ffdc7c7c9a0f6731060cc))
* **ci:** support pinned ty checks ([94c3b51](https://github.com/opencadc/canfar/commit/94c3b515e49fb4b98ebac80b15bf48659f68a65e))
* **cli:** align stats configuration typing with pinned checker ([435f351](https://github.com/opencadc/canfar/commit/435f351e7bbc8ed577a1082b2f8d243ddd3da66f))
* **cli:** await poll task not progress for device timeout ([4e31d17](https://github.com/opencadc/canfar/commit/4e31d17d7b1915a7eb768d0e9fa90240d070a10b))
* **cli:** build create ranges with IntRange and strip help colors in tests ([68bd6ed](https://github.com/opencadc/canfar/commit/68bd6ed0b0fc95a352670cc28cb8c76c38179e5f))
* **cli:** derive banner mode from parsed options ([6b4d77a](https://github.com/opencadc/canfar/commit/6b4d77ac7c65a7ee242f2adddfcf55107fa442ee))
* **cli:** document ps default status filter ([7117a75](https://github.com/opencadc/canfar/commit/7117a751f63a571e5357538f66225d861a0bdb4a))
* **client:** clarify missing-URL server error message ([4f88441](https://github.com/opencadc/canfar/commit/4f884417ad2644861611844feae70c5e0edf791d))
* **client:** ignore empty runtime tokens ([04bca24](https://github.com/opencadc/canfar/commit/04bca24d93101dc98d1bc872593f60f685959a8a))
* **client:** updated httpx connection pool settings ([59681a7](https://github.com/opencadc/canfar/commit/59681a7d95d671d66f93e554cbfb0e00cd9f7124))
* **cli:** exit nonzero and ask for login when not authenticated ([ede9b06](https://github.com/opencadc/canfar/commit/ede9b0659a627233f601f2a77316ef47f43f44d7))
* **cli:** explain unreadable config files instead of a traceback ([b34b56e](https://github.com/opencadc/canfar/commit/b34b56e15e68b23f4b8945e19fe691525b1fc484))
* **cli:** fall back to literal logs on Rich markup errors ([52b6d78](https://github.com/opencadc/canfar/commit/52b6d7837d20c6d8db9595df0b988a254c087508))
* **cli:** handle Rich markup errors in session logs ([1f1a53f](https://github.com/opencadc/canfar/commit/1f1a53fb03d63e3e1e9cd827e51240bf330506c4))
* **cli:** infer setup output from leaf options ([8c3b6fd](https://github.com/opencadc/canfar/commit/8c3b6fdc2aca6d78632018a619df1b1d810dbc91))
* **cli:** list invalid config keys and suggest a reset ([a3d96fe](https://github.com/opencadc/canfar/commit/a3d96fec35b803e2d76a15bbc1c281e1ab73a89e))
* **cli:** make server banner configurable ([417acc2](https://github.com/opencadc/canfar/commit/417acc22cf589181dd7cb459d3df501d52f1e0b2))
* **cli:** preserve banner semantics for passthrough args ([769a110](https://github.com/opencadc/canfar/commit/769a110e91f18b7530d99ef7a41997594bf62763))
* **cli:** satisfy output helper lint ([7238833](https://github.com/opencadc/canfar/commit/7238833b70246ffc6690f9b3ee0d05c79ebe152f))
* **cli:** show GPU stats and configured resource limits ([b035fd6](https://github.com/opencadc/canfar/commit/b035fd68f259c9461a0435e71b272bb86da16cc5))
* **cli:** show GPU stats and configured resource limits ([d133916](https://github.com/opencadc/canfar/commit/d133916c4e68dc2c5296ba991b52d6f30ecb5042))
* **config:** apply domain state transitions atomically ([f06e1c8](https://github.com/opencadc/canfar/commit/f06e1c8959f4ab15a084a0fb6c3ad1cc04a47dc9))
* **config:** persist configuration atomically ([#166](https://github.com/opencadc/canfar/issues/166)) ([f1d8cc7](https://github.com/opencadc/canfar/commit/f1d8cc732c168e150b3b581e8ce6b2810091bf4e))
* **config:** preserve editor mapping validation ([9126c45](https://github.com/opencadc/canfar/commit/9126c45d4f9c38ac1041eeb14508cc696314c632))
* **config:** preserve source-isolated editor validation ([8bb7605](https://github.com/opencadc/canfar/commit/8bb7605dfb6972d36970de4584fbd745aa042423))
* **config:** preserve source-isolated editor validation ([b37fade](https://github.com/opencadc/canfar/commit/b37fade22254e0d6e46ba51eb3a27661191fd9ce))
* **config:** upgrade written version 1 configuration to version 2 ([6c54dff](https://github.com/opencadc/canfar/commit/6c54dff2a75526afefe5697147f281c84552cf53))
* **config:** upgrade written version 1 configuration to version 2 ([19a1fde](https://github.com/opencadc/canfar/commit/19a1fde95404dc6f2729dc94f1789683b2bbf362)), closes [#339](https://github.com/opencadc/canfar/issues/339)
* **config:** validate before atomic persistence ([#166](https://github.com/opencadc/canfar/issues/166)) ([666544f](https://github.com/opencadc/canfar/commit/666544f2648596d68124e72ce55ee8d3c3317ddd))
* **config:** validate normalized storage names ([9de7bcc](https://github.com/opencadc/canfar/commit/9de7bcc481850e6c106fc0a60be592dda3f17648))
* **config:** validate raw storage names ([5f75b13](https://github.com/opencadc/canfar/commit/5f75b13196ae181d3363d79fa99861a3d42969f1))
* **deps:** drop the Intel macOS cryptography cap ([b6c9068](https://github.com/opencadc/canfar/commit/b6c906894da61317f1adb4dadc42854fc653250e))
* **deps:** restore Intel macOS installs and relax dependency floors ([e1ce63c](https://github.com/opencadc/canfar/commit/e1ce63c38cd27ebf544c304523c1c435d3c4d221))
* **discovery:** carry storage failures into activation ([c8f0924](https://github.com/opencadc/canfar/commit/c8f09242f07d7153d9eb22ee79a23012ce3d5412))
* **docs:** align client guidance with implemented contracts ([ce8efa3](https://github.com/opencadc/canfar/commit/ce8efa3819cd1dc3f6b2ae76c34dd9f837c290a5))
* **feedback:** added cli command ([cc2e645](https://github.com/opencadc/canfar/commit/cc2e645585f48767486f6e150f96e69e46839e7c))
* **idp:** discover CADC servers from cadc-west-01 ([e214292](https://github.com/opencadc/canfar/commit/e2142921261c57a35663d9e3b46d06bad8a0b6f3))
* **idp:** discover CADC servers from cadc-west-01 ([ae22ddd](https://github.com/opencadc/canfar/commit/ae22ddd36f05ecced636c8c0b53157c6ea1006ed))
* Intel Mac install guidance, relaxed dependency floors, and readable config errors ([3b9a0ce](https://github.com/opencadc/canfar/commit/3b9a0ce5fbf711c9a66998446096a50052971535))
* keep skill install docs and leak scan accurate ([d352f2a](https://github.com/opencadc/canfar/commit/d352f2a829966eb5749f1d18004ce0a7cb5862f4))
* **logging:** make handler setup idempotent ([40804e8](https://github.com/opencadc/canfar/commit/40804e821da14c4c6c3ade8073eec7889db7ce66))
* **logging:** retain configuration status compatibility ([09776c0](https://github.com/opencadc/canfar/commit/09776c0e833f9be87c28005c693695b5265e48cc))
* **quality:** resolve code-quality findings ([f9ef5ce](https://github.com/opencadc/canfar/commit/f9ef5ce9853d0e059af0d3bc9dbdd17c24e347ff))
* **quality:** resolve PR 276 analyzer findings ([ee63dd8](https://github.com/opencadc/canfar/commit/ee63dd8e15a809bff7de2a2760e2c5ee3559b23d))
* remove references to view all as it is no longer supported ([39f5721](https://github.com/opencadc/canfar/commit/39f5721e4a7061d8e8f717019466933efad71490))
* remove references to view all as it is no longer supported ([49f20c7](https://github.com/opencadc/canfar/commit/49f20c7bf72416ae3c69d3ff136ddcde11117535))
* **server:** harden VOSpace discovery and inspection ([e2bf7b9](https://github.com/opencadc/canfar/commit/e2bf7b900df1e87e8111fe56042b86cdcda12cc9))
* **server:** isolate registry discovery evidence ([1f3cfbe](https://github.com/opencadc/canfar/commit/1f3cfbe295a5cc2111b1008db0eded5ba13de4c8))
* **server:** make storage inspection stateless ([e06c6eb](https://github.com/opencadc/canfar/commit/e06c6ebd60047ea476afbebedc82767afc0d8aa4))
* **server:** preserve enrich annotation contract ([4115da5](https://github.com/opencadc/canfar/commit/4115da5485a2de8817be9761a234f2178a34053b))
* **server:** preserve environment credentials ([afb822f](https://github.com/opencadc/canfar/commit/afb822f0b1f9c47be3c336b1a6fb465576826ce0))
* **sessions:** align destroy_with sync/async keyword-only parity ([4a47e30](https://github.com/opencadc/canfar/commit/4a47e303cd7ece2fd7fba5b93b3f488f6e80f5fc))
* stop vos:/arc from targeting Vault ([523939e](https://github.com/opencadc/canfar/commit/523939eb81eeb8a265e8f7beb8e605b8d556233e))
* **storage:** address authenticated source review ([9cb8d6c](https://github.com/opencadc/canfar/commit/9cb8d6ca01e6c6ebd6bc2ac5c361a98223117b74))
* **storage:** address wave 2 review findings ([4cdd1bf](https://github.com/opencadc/canfar/commit/4cdd1bfc00c6b58afe6f147dda3acae8f84fbf13))
* **storage:** preserve environment credential precedence ([29a49dc](https://github.com/opencadc/canfar/commit/29a49dcb7c019047bb5c0ee091a650ae852586ab))
* **test:** isolate pytest home per run ([169a330](https://github.com/opencadc/canfar/commit/169a330046f88b3df348992cd55aa2f0bc653790))
* **test:** isolate pytest HOME per run ([4b7f610](https://github.com/opencadc/canfar/commit/4b7f61086f4db9301de08116f1223f0382640a0f))
* **tests:** assert recursion policy without rich-rendered text ([20760e9](https://github.com/opencadc/canfar/commit/20760e96d58b7df9754b6cc94aa83ba5aca44b90))
* update docs for replaced functionalityu ([4f1c506](https://github.com/opencadc/canfar/commit/4f1c506ab10a381d4751cdd5827eea56b39ca3be))


### Performance Improvements

* **storage:** cache VOSpace directory listings per command ([5018104](https://github.com/opencadc/canfar/commit/501810479cd22f25e8ae9bcd22378384abbba09d))


### Documentation

* **2026-3.md:** adding missing info and include harbor ugrade ([a4e90ed](https://github.com/opencadc/canfar/commit/a4e90ed0fd262b51413c9a678b036e95b9bf5491))
* **2026-3.md:** CanfarSP 2026.3 draft release notes ([0306d69](https://github.com/opencadc/canfar/commit/0306d6952a1017d7ba77f6e4f0d07ad92fc4f237))
* **2026-3.md:** CanfarSP 2026.3 draft release notes ([53edd68](https://github.com/opencadc/canfar/commit/53edd68a8e7cafb84648a13588ce860f58c72278))
* add wheels-only install steps for Intel Macs ([42be1f6](https://github.com/opencadc/canfar/commit/42be1f64b7eafb0fe204cf669566c813d7c8829f))
* **agents:** drop stale display and auth-context wording ([1f3a286](https://github.com/opencadc/canfar/commit/1f3a286f672c49641eb92e119700b2b34e28cdb4))
* **agents:** drop stale selection and Logfire architecture claims ([3a8092b](https://github.com/opencadc/canfar/commit/3a8092be8fdffaaace947be6b6021322a345581a))
* **agents:** record Intel Mac install, test env, and PR style notes ([a6038a9](https://github.com/opencadc/canfar/commit/a6038a9fa10d7dccfe3831a87665811dc4539fcc))
* **agent:** updated docs ([90e9971](https://github.com/opencadc/canfar/commit/90e997158a94d99696d3437ffdb57ab2ba3969c0))
* align client and storage guidance with dependency updates ([0684e5c](https://github.com/opencadc/canfar/commit/0684e5c678f5819f860664edfb9c8a944a1b2034))
* allocations creation doc ([7a1ed69](https://github.com/opencadc/canfar/commit/7a1ed69a4f192ca16d8825a580719e5f258901ae))
* allocations creation doc ([eff47b5](https://github.com/opencadc/canfar/commit/eff47b58e6ed16e0c5a042a74d8d9cadf46d4406))
* **alma:** replace screenshot guides with text workflow ([4c9d3b2](https://github.com/opencadc/canfar/commit/4c9d3b216dd9a20f14f617413ea5aca1093f0d03))
* **alma:** replace screenshot guides with text workflow ([31ca84d](https://github.com/opencadc/canfar/commit/31ca84da21ebef412ec031b1a7c1a6946de0c60b))
* **alma:** use glossary terminology ([8384e92](https://github.com/opencadc/canfar/commit/8384e9268345c6140858ed5788e3bee18dac9475))
* **auth:** document Python OIDC login ([4c157c7](https://github.com/opencadc/canfar/commit/4c157c765a2908ec60a5bedb567e2e32699209ad))
* **auth:** link Python login guidance ([8813704](https://github.com/opencadc/canfar/commit/8813704d39282df6cc2a1055693f87648fd075b5))
* clarify replica resource allocation ([1930116](https://github.com/opencadc/canfar/commit/193011629627e374f1e57ab5cc5646efbd87c9ee))
* **cli:** align command reference with shipped interface ([3171cb2](https://github.com/opencadc/canfar/commit/3171cb2da0af3fe77089d9c44179ab2a0472a85a))
* **cli:** align command reference with shipped interface ([85b5ac6](https://github.com/opencadc/canfar/commit/85b5ac69936bf1734f93d681c66ea4952e1edcf7))
* **cli:** document create machine output ([#194](https://github.com/opencadc/canfar/issues/194)) ([01dd94f](https://github.com/opencadc/canfar/commit/01dd94f2f926880ed4bd806cadb45bd50929ef61))
* **cli:** document output format option ([a44ab5e](https://github.com/opencadc/canfar/commit/a44ab5e6cdb9021da17378a2b3c7fc99b2af481c))
* **client:** add a Data Access guide for the Python client ([39286e4](https://github.com/opencadc/canfar/commit/39286e45391f8d32728bc0a35bac3836a90fa833))
* **client:** audit Python API documentation ([f8d7d28](https://github.com/opencadc/canfar/commit/f8d7d28bb10cb9b55743595e19a1059214a757fd))
* **client:** audit Python API documentation ([495a5b8](https://github.com/opencadc/canfar/commit/495a5b89d3d93da2f2b4dac4b27f72f5771bede6))
* **client:** close filesystem examples ([7df7a18](https://github.com/opencadc/canfar/commit/7df7a186dfbc795b515ad0ab08d226513d90f0b5))
* **client:** drop the removed auth login alias ([2ad7dc3](https://github.com/opencadc/canfar/commit/2ad7dc32d4b7aadf4e1bfc69ef10d446d22da9bf))
* **client:** name the removed View type in upgrade notes ([4f3b0a2](https://github.com/opencadc/canfar/commit/4f3b0a282cfeea88aa830dd169f4a3a96b70f5b4))
* **client:** updates ([8aafe2e](https://github.com/opencadc/canfar/commit/8aafe2ec911fa5306997288c44167261f0be457f))
* **cli:** quote prune regex examples for shell safety ([a2ccfee](https://github.com/opencadc/canfar/commit/a2ccfee84b5d7161f491113b78c76ed1d53efebd))
* **cli:** remove stale command aliases ([19d22b8](https://github.com/opencadc/canfar/commit/19d22b886871134578e748b81b93212c11200b16))
* close remote after cache setup failures ([72cf887](https://github.com/opencadc/canfar/commit/72cf887530ca86e73da598d01101aa07e1be8f63))
* **community:** feedback guidelines ([cfa991b](https://github.com/opencadc/canfar/commit/cfa991bc1d03d2b831350b89765a3ba7d4a1f9ee))
* **contributing:** document CI test policy ([e0ad198](https://github.com/opencadc/canfar/commit/e0ad198c4120451c5855ce38bf0b55749248e309))
* correct machine output and storage API contracts ([12e5037](https://github.com/opencadc/canfar/commit/12e50377b335d51ab6fbbe8df168957ab98feead))
* **data:** align VOSpace credential ownership ([48306d7](https://github.com/opencadc/canfar/commit/48306d74eb831f0b2c6dfde246e241aa97b2ef0a))
* **data:** call the operand prefix an identifier ([511199f](https://github.com/opencadc/canfar/commit/511199fec2054dc57875a9de4f3a70834c4cd29d))
* **data:** clarify credential and removal policy ([a888015](https://github.com/opencadc/canfar/commit/a8880159b55322886fe774b36ceb67ff6ab4599d))
* **data:** clarify source mapping lifecycle ([5db3df9](https://github.com/opencadc/canfar/commit/5db3df9ec9e8c2ec10c5dd4092bb04775deff143))
* **data:** correct storage names and verified command behaviour ([265b585](https://github.com/opencadc/canfar/commit/265b585574bf1fb2a48ef1565a2d9ade1c2fe270))
* **data:** correct the byte-range caching guidance ([b26261f](https://github.com/opencadc/canfar/commit/b26261f58a875fe454ace903543fbc50bf62980a))
* **data:** document listing, file, and byte-range caching ([63c6f72](https://github.com/opencadc/canfar/commit/63c6f72ed545d02f48e97ba5e4ee14996ad9e836))
* **data:** document supported transfer workflows ([f919b3c](https://github.com/opencadc/canfar/commit/f919b3c181dbbcfbc013c0ce2184c70bda976cf0))
* **data:** explain explicit cross-source copy ([d12b197](https://github.com/opencadc/canfar/commit/d12b197ce110c5b7dc00ea6eace76c51cef3bf98))
* **data:** remove obsolete optional install ([0ef59c9](https://github.com/opencadc/canfar/commit/0ef59c98f71f219e6a2c544b83a9e04374b9021b))
* **data:** separate client and service byte-range limits ([dfe3680](https://github.com/opencadc/canfar/commit/dfe368033ab57dea188f47fd8d4871593666d9cc))
* **data:** use default CADC storage name ([7feaa71](https://github.com/opencadc/canfar/commit/7feaa71e0d455c1d3cd42006922903a6909a7de3))
* **data:** use default CADC storage name ([3ec51a3](https://github.com/opencadc/canfar/commit/3ec51a356d4da5b05eb6176cd319b398dd823dd6))
* **data:** validate VOSpace integration ([e41441a](https://github.com/opencadc/canfar/commit/e41441a0c557c29faa086f92398fb2f1a06796bc))
* **demo:** added typst demo ([f6609e2](https://github.com/opencadc/canfar/commit/f6609e23acda7159f18f83ee6ed156b71c67870f))
* **discussions:** added template ([4b7c8e0](https://github.com/opencadc/canfar/commit/4b7c8e0b145db7fd855340c91aadce400731da4f))
* guide users from first sessions to recoverable pipelines ([d8936e0](https://github.com/opencadc/canfar/commit/d8936e02f3cfce6f727f106e9c37b239525a99e3))
* **install:** condense Intel Mac install guidance ([7f88a36](https://github.com/opencadc/canfar/commit/7f88a365a154382cb8277b02b07227786815d8cb))
* **install:** recommend only uv tool install on Intel Macs ([e481013](https://github.com/opencadc/canfar/commit/e481013b6b0f767056ae26738bf62b89fe08ae7f))
* introduce Data beta and community feedback ([0d96a72](https://github.com/opencadc/canfar/commit/0d96a72761cc6dc7063d6cd97049ae3743133efa))
* **issues:** templates ([ac46fe1](https://github.com/opencadc/canfar/commit/ac46fe1ae3d104cdd3fbe8333c9efb7cbe17eee1))
* **logging:** publish canonical observability policy ([#193](https://github.com/opencadc/canfar/issues/193)) ([f69f2a0](https://github.com/opencadc/canfar/commit/f69f2a0e0de98ecaa73d76a33a9e1259f586244a))
* **maintainability:** record audit and Authlib research ([#156](https://github.com/opencadc/canfar/issues/156)) ([3b2691f](https://github.com/opencadc/canfar/commit/3b2691fdd613e1ceda4a985f8a22b1184bb2732e))
* make client data guide canonical ([8312d28](https://github.com/opencadc/canfar/commit/8312d2883aebfb30f27dfd2adbef62dfc05a1c37))
* **platform:** align IDP and server terms ([f175c98](https://github.com/opencadc/canfar/commit/f175c981b823ad87199fcbbccf0c93534e7bfbc9))
* **platform:** describe limits as each provider's, with CANFAR's values ([96d23d7](https://github.com/opencadc/canfar/commit/96d23d7e069b5b2839a85d2391d602c67b2b100c))
* **platform:** document Session limits and concurrent storage use ([a498b7a](https://github.com/opencadc/canfar/commit/a498b7a5aae7cdf03ce04de66e891b345c5d7070))
* **platform:** explain flexible and fixed session limits with CLI discovery ([d0a770e](https://github.com/opencadc/canfar/commit/d0a770e87ff3a9096783096b5fd5dddb0774b31f))
* **platform:** record operator facts confirmed by a maintainer ([3776432](https://github.com/opencadc/canfar/commit/377643216b0743985d8b417d46d5308d3b74458a))
* **platform:** upstream verified platform knowledge from the skills ([af0ed56](https://github.com/opencadc/canfar/commit/af0ed564352856b05c498ac60fd9e17dc18c1ac2))
* **platform:** use deployment-neutral server examples ([e749871](https://github.com/opencadc/canfar/commit/e749871ae49977dfd0ba4fb05ae9d1eb70f66715))
* **readme:** modify canfar open to use json + jq ([#128](https://github.com/opencadc/canfar/issues/128)) ([ac2c3de](https://github.com/opencadc/canfar/commit/ac2c3deb58d0500827b8968a0fd536954d52a0fe))
* **release:** note storage-ui rename and fix helm install examples ([9f015b7](https://github.com/opencadc/canfar/commit/9f015b767cfb5cab62f4ba40f3ca0663904939a0))
* **release:** note storage-ui rename and fix helm install examples ([18134de](https://github.com/opencadc/canfar/commit/18134de7b28cd3ff711a9934aea949e0005f4142))
* **release:** removed discussions ([1134227](https://github.com/opencadc/canfar/commit/11342273d6c6eceaeb18cbd9e5bd44087b841a09))
* **release:** removed discussions ([5268edd](https://github.com/opencadc/canfar/commit/5268edd2efd3fbfc8671fc185f62351a8df28c93))
* **releases:** drop replica and config editor bullets from 2026.3 ([8a457d6](https://github.com/opencadc/canfar/commit/8a457d6935245b8f01cd4035e97b031fc45ee860))
* **releases:** expand canfar 1.5.0 notes in 2026.3 ([f19cece](https://github.com/opencadc/canfar/commit/f19cecec1ed1b4b8f023d3af0adeac1570a8f65c))
* **releases:** expand canfar v1.5.0+ notes in 2026.3 ([6194ab7](https://github.com/opencadc/canfar/commit/6194ab7cbe0eab3108485e0650311090ba7e472a))
* **releases:** restore platform release notes from v1.4.1 ([c70a2c2](https://github.com/opencadc/canfar/commit/c70a2c27463188e7f7b0c22da0c77d04c1922801))
* **releases:** restore platform release notes from v1.4.1 ([d4ee1d6](https://github.com/opencadc/canfar/commit/d4ee1d667f998145b7256dcefcaa30d7dfcf0e10))
* **releases:** tighten 2026.3 client data and session notes ([9c18e8e](https://github.com/opencadc/canfar/commit/9c18e8e90e0b0d1ce2843ee3108b69ec9bb9fcb6))
* **releases:** use v1.5.0+ in client section heading ([5c69fc6](https://github.com/opencadc/canfar/commit/5c69fc6bcc6eb0e5268d6a7165d88a98c92e23ab))
* **release:** tighten 2026.3 release note wording ([608eca7](https://github.com/opencadc/canfar/commit/608eca7e1d9cc4d22a48d9f0cf1f6ba58eeb23b5))
* **release:** update v1.5.0 wording for 2026.3 ([4ac95cd](https://github.com/opencadc/canfar/commit/4ac95cd901d780e228580939e88802fdf3af337d))
* **release:** update v1.5.0 wording for 2026.3 ([b15a7a8](https://github.com/opencadc/canfar/commit/b15a7a80a404cf9dcf4f11fa8711e5391ba0faa1))
* restore familiar navigation and legacy bookmarks ([de35c4c](https://github.com/opencadc/canfar/commit/de35c4cf92c5e71484c8f10cb8483e4849a524f3))
* restore science workflows and document client upgrades ([6ccf7c4](https://github.com/opencadc/canfar/commit/6ccf7c4738109c65e619b95d355501e37db54758))
* **site:** align platform workflows and support guidance ([4cb6e1b](https://github.com/opencadc/canfar/commit/4cb6e1ba64aa3897cb72e86a5df42e544cfa4e71))
* **site:** remove unreferenced legacy assets ([4fa4c68](https://github.com/opencadc/canfar/commit/4fa4c6806e825c70da75e993a5e7ecffa9b676f8))
* **skills:** updated docs for agentic skills ([0a9ba1e](https://github.com/opencadc/canfar/commit/0a9ba1ead84960be7b62572a8ac78b9618e0eaab))
* **skills:** updated docs for agentic skills ([c9222b6](https://github.com/opencadc/canfar/commit/c9222b6e3f03d087c27b4cc28afbe6d3cc528f9d))
* **storage:** clarify explicit filesystem and staging workflows ([8bb5991](https://github.com/opencadc/canfar/commit/8bb5991ec45c4a7dc80c4d9f03fb2994d5b10a6c))
* **storage:** correct filesystem lifecycle examples ([3a19541](https://github.com/opencadc/canfar/commit/3a1954128644492bbc2028c1ffb6e1d255737b4c))
* **storage:** document explicit filesystem access ([4b54f7a](https://github.com/opencadc/canfar/commit/4b54f7a34bf176bfc61e38e78e6f6a13ced904fe))
* update notification for allocations ([c27f21c](https://github.com/opencadc/canfar/commit/c27f21cc7b82b752095f2f8100128f32b206452e))
* use Session terminology in user guides ([99dd809](https://github.com/opencadc/canfar/commit/99dd80932f06190c4c1d9770ea721da3b359ac58))

## [1.4.1](https://github.com/opencadc/canfar/compare/v1.4.0...v1.4.1) (2026-06-11)


### Bug Fixes

* **docs:** updated compatibility notes ([3eb0ee2](https://github.com/opencadc/canfar/commit/3eb0ee2876e5e314fee1c6da51ad38985e8aab79))
* typo and link fix ([2fe2ec9](https://github.com/opencadc/canfar/commit/2fe2ec9fb200d319a4ccc27d26c3c1ac02b4cd5c))


### Documentation

* add latest to list of releases and add platform notes ([440de9f](https://github.com/opencadc/canfar/commit/440de9f9091693e48e2b021a9ba73f09746e5c24))
* add reference link ([36f8afe](https://github.com/opencadc/canfar/commit/36f8afe4406abd3f9fa4f04c1c6709f6a1007a02))

## [1.4.0](https://github.com/opencadc/canfar/compare/v1.3.5...v1.4.0) (2026-06-11)


### Features

* **2026.2:** new login flow, manage identities & servers, script-friendly machine output, support for new ui ([70441f2](https://github.com/opencadc/canfar/commit/70441f25f538198afaac5bdcbf6770d61a82e9f8))
* **config:** key servers by name and simplify config get/set ([eb98a23](https://github.com/opencadc/canfar/commit/eb98a2335452773b34b568d3602cffb6cbca83ea))


### Bug Fixes

* **ci:** configure codecov coverage statuses ([9539995](https://github.com/opencadc/canfar/commit/9539995285579b4fb9e24a97c0a8f726e7512110))
* **ci:** relaxed int tests ([7fccadd](https://github.com/opencadc/canfar/commit/7fccadde5d388dba59be7d4371db4c45ea797d4b))
* **ci:** relaxing test coverage due to network instability ([79366b9](https://github.com/opencadc/canfar/commit/79366b93953f58fb9ae62e6aa046034344b83b68))
* **client:** skip expiry hook when runtime credentials active ([#115](https://github.com/opencadc/canfar/issues/115)) ([7250f9e](https://github.com/opencadc/canfar/commit/7250f9ee04354335af9d58d21927e4bb3410afbd))
* **deps:** update ([4a55ecc](https://github.com/opencadc/canfar/commit/4a55eccca309563f6b352a96ac6abe08db165fe1))
* **deps:** updated dependabot and pre-commit ([679d22f](https://github.com/opencadc/canfar/commit/679d22f5c0cdf1dd034ccc6a89ddf8c51de58c34))
* **dockerfile:** entrypoint ([fa264d1](https://github.com/opencadc/canfar/commit/fa264d128c9ba6a1cf7718fa67548f75e825e4f9))
* parameter name from 'server' to 'url' ([cda9af1](https://github.com/opencadc/canfar/commit/cda9af1c6e0e6fddcc0fc5d6bf8bc8ca529c0621))
* **security:** token permissions ([ba94fee](https://github.com/opencadc/canfar/commit/ba94fee0fd891c4673969270c0e82a19a6a439a1))
* **style:** lint ([8853536](https://github.com/opencadc/canfar/commit/8853536ec319a8e2d1acb1caad93247e6ab4eb93))
* **syntax:** improvement for if/else ([48265d5](https://github.com/opencadc/canfar/commit/48265d517cedc1ca9972460d86f972dea74e6d01))
* **test:** use cross-platform isolated HOME for pytest ([1132f82](https://github.com/opencadc/canfar/commit/1132f82dddf93e9b343505452a24f83c658081e2))


### Documentation

* add Server Name glossary and agent memory for dict-keyed config ([bfaf6f8](https://github.com/opencadc/canfar/commit/bfaf6f874a04b337ff8208aa5af85e11e407257e))
* **adr:** record server name as configuration identity ([a91ca7e](https://github.com/opencadc/canfar/commit/a91ca7ef3bf015a54586eae3ace26e49e7be718b))
* **agents:** record runtime credential hook precedence ([b7d3c61](https://github.com/opencadc/canfar/commit/b7d3c6131def54c0f8671c3fff8cdd277d028ee0))
* **readme:** href-fix ([cd5946d](https://github.com/opencadc/canfar/commit/cd5946d46440442a8d87d58efd4cb2739e7c13e2))
* **release-notes:** fix for deployment link ([83aab54](https://github.com/opencadc/canfar/commit/83aab5466876859c86cafc74c621fb6305c7609b))
* **release-notes:** note GH [#115](https://github.com/opencadc/canfar/issues/115) runtime credential expiry fix ([2bb6293](https://github.com/opencadc/canfar/commit/2bb6293188dfefb958a4dfbceb767bea6e2983c4))
* **release-notes:** typos ([11e5b3e](https://github.com/opencadc/canfar/commit/11e5b3e405efdd9183dc52d7857e8c99d83ecb29))
* **release:** 2026.2 feedback ([ee2aa39](https://github.com/opencadc/canfar/commit/ee2aa39de5c74c9eef73ffcd1109619759457a68))
* **release:** Draft version of the 2026.2 release notes ([ef59d1c](https://github.com/opencadc/canfar/commit/ef59d1c493efbc3d628c041c2aa633f6073aed89))

## [1.3.5](https://github.com/opencadc/canfar/compare/v1.3.4...v1.3.5) (2026-04-28)


### Bug Fixes

* release note versions ([1df92d9](https://github.com/opencadc/canfar/commit/1df92d97ed4eb68ff8820ca7fb816552b0b7a239))

## [1.3.4](https://github.com/opencadc/canfar/compare/v1.3.3...v1.3.4) (2026-03-31)


### Bug Fixes

* **logging:** enhanced error handling in session management for HTTP task failures. ([0b57d75](https://github.com/opencadc/canfar/commit/0b57d7532b93ab839d21141701ff4ad0a92b8dca))

## [1.3.3](https://github.com/opencadc/canfar/compare/v1.3.2...v1.3.3) (2026-03-04)


### Documentation

* **platform:** Refine Canadian spelling preference to use -ize ([b8d9d5d](https://github.com/opencadc/canfar/commit/b8d9d5d776f67c8c50f9481f6729015831396d8a))
* **platform:** Review, Canadian English, fix links, reduce redundancy, tone & external refs ([5abd45b](https://github.com/opencadc/canfar/commit/5abd45b3b5d857a5f2d67ae995a6aa5b1eca588e))

## [1.3.2](https://github.com/opencadc/canfar/compare/v1.3.1...v1.3.2) (2026-02-26)


### Documentation

* put latest release on top in side nave ([1a3abd2](https://github.com/opencadc/canfar/commit/1a3abd234e11b74a4268533ed8b07b28de8bf4a3))

## [1.3.1](https://github.com/opencadc/canfar/compare/v1.3.0...v1.3.1) (2026-02-26)


### Bug Fixes

* **ci:** added timeouts to workflows and fixed Dockerfile ([a6ec24b](https://github.com/opencadc/canfar/commit/a6ec24bcfa747dc790e833cd580c3436afa1dc7d))
* **dockerfile:** added healthcheck ([95c6e05](https://github.com/opencadc/canfar/commit/95c6e051c53b39718b9628325f7ead8e413267eb))


### Documentation

* **2026.1-release-notes:** Docs ready for review ([44a97bf](https://github.com/opencadc/canfar/commit/44a97bfe6d046834b9a3c1dcde15b003d00620a2))
* **2026.1-release-notes:** First draft of release 2026.1 release notes ([3f98fc9](https://github.com/opencadc/canfar/commit/3f98fc94bc0200b913e5dbd3abf3213ccd7ce595))
* add comprehensive CVMFS software repository guide ([7ee0e1e](https://github.com/opencadc/canfar/commit/7ee0e1e425605b47263824f660b9f6c2c94223d9))
* **New-Session-API-section:** Draft for new section describing how to use the API of some interactive sessions ([d1dae3e](https://github.com/opencadc/canfar/commit/d1dae3eb7377d73344f2dee7f54c469f37eb572f))
* refine CVMFS guide for beginner and advanced users ([da02025](https://github.com/opencadc/canfar/commit/da020257065eaff85f2d4f2b1cd7a26d570c5bac))
* update release versions ([8fffcde](https://github.com/opencadc/canfar/commit/8fffcded8c9a5ce024c600b91b1a35655151f361))

## [1.3.0](https://github.com/opencadc/canfar/compare/v1.2.0...v1.3.0) (2026-02-10)


### Features

* add image ls CLI command ([1343a13](https://github.com/opencadc/canfar/commit/1343a1312148000c57e8fa375a81af0817dd06e4))
* handle empty image list ([249e8a3](https://github.com/opencadc/canfar/commit/249e8a3ed0f2d88a0b9bcaec312ebd2ff547fb25))


### Bug Fixes

* **cli:** image ([f46d0dd](https://github.com/opencadc/canfar/commit/f46d0dd3dfdf696984f4bb188736aadb494f7ce9))
* **cli:** image ([e4e16a7](https://github.com/opencadc/canfar/commit/e4e16a72aa41b5ab2007d1d7e7e949f41ce56840))
* **cli:** images ([c6a9d04](https://github.com/opencadc/canfar/commit/c6a9d0414c1efced88aefe10b1c11532cd4f6d61))
* forgot to save files ([430b2d2](https://github.com/opencadc/canfar/commit/430b2d2925212dba33474661b12b10e8f50a0c34))
* **package:** updated dockerfile and build ([a3cbe1b](https://github.com/opencadc/canfar/commit/a3cbe1b9de647f158341186a46f2d6ab8283a0f3))


### Documentation

* documentation corrections and clarity with long switches ([8873395](https://github.com/opencadc/canfar/commit/887339515817c4e69ce64893dba0ff1df8659b56))
* remove drac references ([eb91fc3](https://github.com/opencadc/canfar/commit/eb91fc320a76d9a60196ff81bef1a6c983f82029))
* small update for desktop doc ([b303e12](https://github.com/opencadc/canfar/commit/b303e12071138fe8e7c5c6ad267f38b00b6eee85))

## [1.2.0](https://github.com/opencadc/canfar/compare/v1.1.1...v1.2.0) (2025-12-22)


### Features

* **cli:** added console configuration parameter, which allows the user to overload any parameter for the rich.console.Console ([9336383](https://github.com/opencadc/canfar/commit/933638395a57a53d793617a5fa323ef30880787b))
* **console:** added functionality to change the console width of the output from the cli ([72719b3](https://github.com/opencadc/canfar/commit/72719b321bc6e723c26f7a01d1c2a71fc7021c65))
* **demos:** added srcnet workshop demo ([f6cbcb9](https://github.com/opencadc/canfar/commit/f6cbcb9d284c68aec6ca15730a4b5137495295c9))
* **prune:** allow regex-aware prefix matching with logging when using `canfar prune` or session api function `destroy_with` ([16e5f25](https://github.com/opencadc/canfar/commit/16e5f257663687bd2f3b6639f173ec811dd72f24)), closes [#68](https://github.com/opencadc/canfar/issues/68)


### Bug Fixes

* **cli:** added new canfar servers to login process ([fb875ee](https://github.com/opencadc/canfar/commit/fb875eea47e9ed8d762cd32eac445969a7ac1a60))
* **docs:** added pipx installation instructions ([b2ebfc7](https://github.com/opencadc/canfar/commit/b2ebfc734a06a8b3b9ae9efd4bbb57d329945569))
* fix versions ([882981a](https://github.com/opencadc/canfar/commit/882981a3cd22f6f3f2fcdb4e6a6b94204cce69d9))
* formatting issues in quick-start documentation ([33df44a](https://github.com/opencadc/canfar/commit/33df44a3f438379b158c0645c49932d971caf385))
* **httpx:** added much better timeout handling error msgs for users and improve https status errors for both sync and async clients ([187305b](https://github.com/opencadc/canfar/commit/187305b53d7b6546c74e2507f40ade4cd73eb6e8)), closes [#67](https://github.com/opencadc/canfar/issues/67)
* **session:** improved httpx error message ([848ce15](https://github.com/opencadc/canfar/commit/848ce15cb5603119227a7c5c85fa373f9327b685))
* **session:** session.connect now first checks if the session is Running before trying to open it ([b06ad86](https://github.com/opencadc/canfar/commit/b06ad86b61e984ae181e0ef251b6764d9d1f8730)), closes [#70](https://github.com/opencadc/canfar/issues/70)


### Documentation

* **canfar:** added placeholder docs for 2026.1 release notes with the currently released bugfixes ([6046e9e](https://github.com/opencadc/canfar/commit/6046e9e4a6644a584a02e843af79e57c065692f9))
* **fix:** toc, navigation ([d965831](https://github.com/opencadc/canfar/commit/d965831e3816089743fbd7ec4e21e1abd035fefe))

## [1.1.1](https://github.com/opencadc/canfar/compare/v1.1.0...v1.1.1) (2025-11-26)


### Documentation

* update release versionss ([651fc47](https://github.com/opencadc/canfar/commit/651fc4777f7fba60eb104d8e8129abea7041adfe))

## [1.1.0](https://github.com/opencadc/canfar/compare/v1.0.4...v1.1.0) (2025-11-25)


### Features

* **cli:** enhanced resilience when handling session data from skaha api ([2662f89](https://github.com/opencadc/canfar/commit/2662f891d19e151e3dc5b3e69a0fabbe6d273085))


### Bug Fixes

* **auth:** better reporting for x509 cert date validity errors ([47e800b](https://github.com/opencadc/canfar/commit/47e800b273e30564e6d6c4fbcbd4417895a317c2))
* **build:** updated dependencies to support python 3.14 ([664011c](https://github.com/opencadc/canfar/commit/664011cdd5866e0afbb896b2e17ea23a26f75597))
* **cli:** properly print cert errors ([7cfe834](https://github.com/opencadc/canfar/commit/7cfe834d6335a5af71329ebc9c502ab07e983ed4))
* remove instances expectation from stats ([aad2656](https://github.com/opencadc/canfar/commit/aad2656b0819f27df3dfbc66e322863724af3cd3))
* **sessions:** added debug logging to all async session requests ([bd4b5a4](https://github.com/opencadc/canfar/commit/bd4b5a49c9bc3c2eb3f09fb86ca73ea434bab328))


### Documentation

* add deployments documentation link ([2a4cc49](https://github.com/opencadc/canfar/commit/2a4cc49400538eb3dafdede85689243551e3ef1d))
* **best-practices:** for containerizing ([5d05f80](https://github.com/opencadc/canfar/commit/5d05f80c2cba7626b7c4069446fc2538a6322d48))
* improve deployments link naming ([76c89ef](https://github.com/opencadc/canfar/commit/76c89ef10728176dd17d8088815df166ba514893))
* **mkdocs:** added best-practices to the edge docs ([6be501c](https://github.com/opencadc/canfar/commit/6be501c4d178d8b721278fdd74d635e6361a0fc4))
* **platform:** added best practices for end users ([0c747ea](https://github.com/opencadc/canfar/commit/0c747ea28d1bd7b02792baaafb3403e96f4600ce))
* **release-notes:** change release notes structure, added 2025.2 ([a876880](https://github.com/opencadc/canfar/commit/a8768806e8e7a871e426c4e52bedecd4448121f0))
* **releases:** 2025.2 release note updates ([21cd759](https://github.com/opencadc/canfar/commit/21cd7595824c3bcc0c19078b92233f6752154e67))
* **releases:** Release process, roadmap, and contributions ([ec7e46c](https://github.com/opencadc/canfar/commit/ec7e46c5df15da7429bb630714a91fd02cc50d90))
* **releases:** typo ([2224c02](https://github.com/opencadc/canfar/commit/2224c02d2d90a8ab4a1adaed76138294d91ddb5b))
* **releases:** Update of general release information ([4763715](https://github.com/opencadc/canfar/commit/47637158e91ef5d482d7a973c8ca9e8549e6b40d))

## [1.0.4](https://github.com/opencadc/canfar/compare/v1.0.3...v1.0.4) (2025-09-26)


### Bug Fixes

* **docs:** updated colors for better accessibility in dark mode ([a169037](https://github.com/opencadc/canfar/commit/a16903723f8bf4fc740fb49fd046b72dc27ddcfc))


### Documentation

* **conduct:** updated links ([03576d1](https://github.com/opencadc/canfar/commit/03576d1d897a42af4e1e8e7cc70b0a5c0ab29096))
* **fixes:** updates to landing page ([112c5ca](https://github.com/opencadc/canfar/commit/112c5ca4dd2230d3d455d3f6c5918e553edc2b22))
* **support:** updated support help page to remove repition ([092aae5](https://github.com/opencadc/canfar/commit/092aae5ef5794ce2e1bdae7bc01548e755b7081b))

## [1.0.3](https://github.com/opencadc/canfar/compare/v1.0.2...v1.0.3) (2025-09-23)


### Bug Fixes

* **docs:** updated docs with link to the platform ([39aead3](https://github.com/opencadc/canfar/commit/39aead3ac22c2e488a899b171e0414b51f24193b))
* **docs:** updates for community docs ([57d0d6f](https://github.com/opencadc/canfar/commit/57d0d6f25cded4bfb8cbba23584bbd8a5a9d69b4))

## [1.0.2](https://github.com/opencadc/canfar/compare/v1.0.1...v1.0.2) (2025-09-16)


### Bug Fixes

* **defaults:** updated default config to use v1 server api ([447b17e](https://github.com/opencadc/canfar/commit/447b17ec37072bf6b08d279baafe7f8d561d6afd))
* **session:** default destroy_with not targets `Completed` jobs ([08581be](https://github.com/opencadc/canfar/commit/08581bed48b4530142ae54418ff6b168655dee5b))
* **sessions:** image parameter now is not locked down to images.canfar.net to support local variations in all SRCnet deployments ([2b69c52](https://github.com/opencadc/canfar/commit/2b69c521b7757a390b97aaac677eecffa8ae4b8b))
* **sessions:** removed no longer needed view=event param during http get ([6afb91c](https://github.com/opencadc/canfar/commit/6afb91c10b6309090128425331e8e2267e525794))


### Documentation

* overhaul and clarify platform guides, containers, sessions, storage, permissions, and mkdocs config ([db52b02](https://github.com/opencadc/canfar/commit/db52b025ccda768fc113b735381a9bc2c3c81b69))
* **release-notes:** consolidation ([7cbebae](https://github.com/opencadc/canfar/commit/7cbebae106ebc45b902a90c6da625b7ce4b69521))
* **updates:** for breaking changes between v0 and v1 api ([d58bd6c](https://github.com/opencadc/canfar/commit/d58bd6cf173cc4cf2394a2062a446ab85b8b1def))

## [1.0.1](https://github.com/opencadc/canfar/compare/v1.0.0...v1.0.1) (2025-09-11)


### Bug Fixes

* correct typos in release notes ([def5f3c](https://github.com/opencadc/canfar/commit/def5f3c6f966f5857f850a53456d6b080ecfc75f))


### Documentation

* **about-page:** removed outedated governance info ([16ff6cc](https://github.com/opencadc/canfar/commit/16ff6ccf6ec2d7a78aa171cd731d6cd028a3827e))
* **alma:** fix image paths to sessions/images where needed ([a8524e7](https://github.com/opencadc/canfar/commit/a8524e74467f75e9a0b31b7d75772cb7553c4928))
* **batch:** fix CLI and API syntax errors ([160b801](https://github.com/opencadc/canfar/commit/160b801a066750ca5dc82ebdf3706ffaf147b218))
* **cleanup:** fixes for relatives paths, removed redundant toc in platform docs, fixes docstrings ([390d10b](https://github.com/opencadc/canfar/commit/390d10be37a5be4905b5793d62350788ced68551))
* **release-notes:** add CanfarSP 2025.1 announcement and version info ([30c61d1](https://github.com/opencadc/canfar/commit/30c61d13692afad49453174a29c6d980068dd4eb))
* **release-notes:** fixes ([4aaf24b](https://github.com/opencadc/canfar/commit/4aaf24b8d2bd815ea00fa6914b27a77274c448f5))
* **release-notes:** update release notes ([9f73c77](https://github.com/opencadc/canfar/commit/9f73c77d54859926c22e4ff50b0839c8410e3215))
* **release-notes:** v1.0.1 ([d4d4d0d](https://github.com/opencadc/canfar/commit/d4d4d0d1d947b0094e65fa64cd3f16015ff77de3))

## [1.0.0](https://github.com/opencadc/canfar/compare/canfar-v0.8.0...canfar-v1.0.0) (2025-09-09)


### ⚠ BREAKING CHANGES

* **project:** - The configuration directory has moved from `~/.skaha` to `~/.canfar`.

### Features

* **api:** added support for flexible user sessions ([c9b5b98](https://github.com/opencadc/canfar/commit/c9b5b986bcf933b364276f2c02146201a6829998))
* **auth:** add HTTPx authentication hooks for token refresh ([489066d](https://github.com/opencadc/canfar/commit/489066d560d883f1bad77521e6fa5a02e754b494))
* **auth:** add OIDC authentication hooks for automatic token refresh ([bc4596f](https://github.com/opencadc/canfar/commit/bc4596fdad62db016a7cc81f00150a5fd2e85150))
* **auth:** added oidc device flow logic ([1013cf5](https://github.com/opencadc/canfar/commit/1013cf551dceaafeeed25a2e1fdd11a8c375c9d5))
* **auth:** added x509 cert get logic ([657a97d](https://github.com/opencadc/canfar/commit/657a97de3c455e8ab26c1eb84a4dd794f4ebd5eb))
* **auth:** implement async and sync OIDC token refresh functions ([b43b05f](https://github.com/opencadc/canfar/commit/b43b05f60c70c8c95d2b4e9e6052df44b2e35d59))
* **auth:** server info is now saved for each auth config ([1788c1e](https://github.com/opencadc/canfar/commit/1788c1e35a93142b47a20c2d71c5f8609a40d05b))
* **build:** added edge container build and attestation ([d07e008](https://github.com/opencadc/canfar/commit/d07e008dd8c4de36a8e20ca50f5a91dc03f8afd4))
* **cli:** added `skaha open` command to open sessions in a web browser. Made skaha info more readable ([c932187](https://github.com/opencadc/canfar/commit/c932187838c8c2f2a544dbde396ea79b484b661e))
* **cli:** added auth cmds: list, switch, rm & purge ([6ab0bd8](https://github.com/opencadc/canfar/commit/6ab0bd8c15c14fdbd5ada3c75bf68af022e7c186))
* **cli:** added capability to discover vosi capabilities of a server ([da70dde](https://github.com/opencadc/canfar/commit/da70ddeb3d419c5aa2ecb60786af0b4dd3de0676))
* **cli:** added entrypoing cf ([cf3fce8](https://github.com/opencadc/canfar/commit/cf3fce8dc49fc7c763bab218dd896a0ff22bb414))
* **cli:** added feat to auto discover skaha servers ([46eb565](https://github.com/opencadc/canfar/commit/46eb565e00e3bf4ff95020d87f15a93d64f16d4a))
* **cli:** added list, ls to skaha ps as aliases ([c88eb6a](https://github.com/opencadc/canfar/commit/c88eb6ab7369dd88a3e7b27e58a9c751f403e917))
* **cli:** added support for using the CLI as canfar ([5051af1](https://github.com/opencadc/canfar/commit/5051af190e188d2231d9aea98056b52d2eb65725))
* **client:** add expiry property and enhance SSL context handling for authentication ([cb6261a](https://github.com/opencadc/canfar/commit/cb6261aaad67126c32ac350de42777ea8ae21d6f))
* **client:** added logic to catch AuthExpiryError when the auth context is expired ([49c106e](https://github.com/opencadc/canfar/commit/49c106e6c0594197c1dd03c4b47daeafb768f790))
* **client:** added loglevel to configure the python logging levels ([431f46d](https://github.com/opencadc/canfar/commit/431f46dd4abebff53edb1485a5d5064ef432f3bf))
* **client:** added token support to skaha client ([6c7c748](https://github.com/opencadc/canfar/commit/6c7c7486b6a078a77b5a6b42e2c8162d95ff80f7))
* **client:** enhance SkahaClient documentation and improve authentication handling ([1e6b770](https://github.com/opencadc/canfar/commit/1e6b7708d009a207ccf60ee8aaa233df26f8ef97))
* **client:** significant improvements to the base skaha client to support context managers ([a197553](https://github.com/opencadc/canfar/commit/a19755376984a338e8ea56d73f9bec71463c7a34))
* **client:** updated skaha client to use httpx instead of requests ([4c10de8](https://github.com/opencadc/canfar/commit/4c10de87451e9687fe29c17f363e5736b36e8203))
* **cli:** work-in-process ([2e646ab](https://github.com/opencadc/canfar/commit/2e646ab2586701f908d78844f94a3bc41b0c6a65))
* **codecov:** added badge ([373412d](https://github.com/opencadc/canfar/commit/373412d8f8b6a806b111a5d8dac89c64a876d6b3))
* **config:** updated auth config to provide valid & expired checks for all auth types and added tests ([4dc6929](https://github.com/opencadc/canfar/commit/4dc6929b7538d3a230a9c1d4c3a134ec9835ec7c))
* **context:** updates to context.resources api ([4d08876](https://github.com/opencadc/canfar/commit/4d08876de0b49201ddef0b8c9ddc01f022fcf11f))
* **discover:** added functionality to discover skaha servers from registries and also added tests ([5857772](https://github.com/opencadc/canfar/commit/5857772563d354ad0ad5a90c0620b4689f904b54))
* **dockerfile:** added base dockerfile for the project ([28f7e51](https://github.com/opencadc/canfar/commit/28f7e5120d500081c44083f1141eeeacf89e1305))
* **docs:** added docs about canfar ([297156c](https://github.com/opencadc/canfar/commit/297156c9820a7378d6e173dcf7b3c9101f92886e))
* **docs:** added docs about canfar ([76b69b1](https://github.com/opencadc/canfar/commit/76b69b13b840dc7ca61cbbaca7fa322ecacb4e8c))
* **docs:** added realease notes ([18a0d30](https://github.com/opencadc/canfar/commit/18a0d3061475635f32c87b11a0041d42bca75a2a))
* **docs:** importing science container docs with history ([f388602](https://github.com/opencadc/canfar/commit/f3886023eef48f8b4d99ee32dbc102a791602dc6))
* **docs:** reorg from scicon docs ([85ca36c](https://github.com/opencadc/canfar/commit/85ca36c1c1a96b08ad14726f38658112be1921df))
* **docs:** significant updates for client docs to provide sync/async variations of most python calls ([7eacf8f](https://github.com/opencadc/canfar/commit/7eacf8f5440e81286b53a81bb53b064fb558d962))
* **docs:** significant updates for client docs to provide sync/async variations of most python calls ([c86ae6b](https://github.com/opencadc/canfar/commit/c86ae6b4ccbe21d18104f2c6cca6028a5e08e180))
* **docs:** updated README, and the cleaned up the main landing page significantly ([4618ed2](https://github.com/opencadc/canfar/commit/4618ed286e989375e775613e22d10ac03b858346))
* **docs:** updated README, and the cleaned up the main landing page significantly ([2745b60](https://github.com/opencadc/canfar/commit/2745b60f5a23c8058e9a14c3b63cf690f9cbade0))
* **docs:** updates to documentation theme and features ([5289571](https://github.com/opencadc/canfar/commit/5289571f84fd4d81f723f31d688f0a70d2f6e0b8))
* **exceptions:** added skaha exception classes ([0651191](https://github.com/opencadc/canfar/commit/0651191ace890b489af64af6cd49cd892871fe38))
* **garble:** added fernet and rot13 ciphers to encrypt/obsfucate sensitive info ([7204879](https://github.com/opencadc/canfar/commit/72048791e297c46cd4a2d738ae4a25dc545348ff))
* **github-actions:** added pypi release action and updated client payload ([b0b3593](https://github.com/opencadc/canfar/commit/b0b3593d7166559032de099cf829a96203126f78))
* **helpers:** added code to to split tasks for large scale processing ([6ffe5cb](https://github.com/opencadc/canfar/commit/6ffe5cb3328628f3782477d2927b2b458e477bc8))
* **hooks:** added cli tool typer hook for multiple command aliases ([6c5bc15](https://github.com/opencadc/canfar/commit/6c5bc150f969bf49edd14273a4aaef80f31fa57b))
* **logging:** added comprehensive rich based logger for the project ([a48c520](https://github.com/opencadc/canfar/commit/a48c520390db965825a0053722789cdb31812dab))
* **logs:** added stdout for printing logs in terminal ([0c34cad](https://github.com/opencadc/canfar/commit/0c34cada7fee945d710727222b27e17e7d46bd06))
* **models:** added http models for the client ([0679e8f](https://github.com/opencadc/canfar/commit/0679e8f86055f01a4e54b4c63fe8e77ddc8d88b6))
* **models:** added supported auth tracking to upstream servers model ([7098327](https://github.com/opencadc/canfar/commit/7098327a5d984031433996d216453c3ccf163004))
* **models:** all client models have been moved to skaha.models ([a07c676](https://github.com/opencadc/canfar/commit/a07c6760ff824a6dcc647a67be2a9abcc27cf52d))
* **oidc:** added tests and made the oidc auth flow async ([0059e12](https://github.com/opencadc/canfar/commit/0059e128015e737ec3f008bf01afb5aa2b667392))
* **project:** This commit renames the project from `skaha` to `canfar` to align with the official support from CADC and create a unified naming scheme for the science platform ([ecf55fb](https://github.com/opencadc/canfar/commit/ecf55fb6c1d91d9b455a7b96d51e0b98c220895e))
* **session:** added new feature to delete sessions with name prefix, kind and status ([056254b](https://github.com/opencadc/canfar/commit/056254b9143daa2721486b801093598f1dbc7baa)), closes [#37](https://github.com/opencadc/canfar/issues/37)
* **session:** added session.events to show deployment events on the cluster, e.g. loading container image etc ([58e9bca](https://github.com/opencadc/canfar/commit/58e9bca90652ffcbcca8eeaecf351123254d62c0))
* **sessions:** added skaha AsyncSession ([2693272](https://github.com/opencadc/canfar/commit/26932724e4533bf1823cfad97e3b9ccc8ef5fd7b))
* **sessions:** added support for firefly ([87d16c1](https://github.com/opencadc/canfar/commit/87d16c1637d5848fbc522c3340c611df40f6d2fa))
* **tests:** add comprehensive tests for OIDC authentication and HTTPx hooks ([be7fb50](https://github.com/opencadc/canfar/commit/be7fb505127cfa2496a852316e3601520cc27d37))
* **types:** added mode, which reflects the auth type of the client ([5781e4a](https://github.com/opencadc/canfar/commit/5781e4ad2c39be0faea78a6a814bb58c0d8cec79))
* **types:** updated to the auth data model ([7f293c4](https://github.com/opencadc/canfar/commit/7f293c43a1a028be38a27787a44f1d781580acc7))
* update release-please configuration and versioning for CANFAR ([b71a8d1](https://github.com/opencadc/canfar/commit/b71a8d1af147742cee8bfbe8b0a2b9b726d61eb9))


### Bug Fixes

* **api:** httpx error catching hook now re-raises the errors rather than execessive printing in stdout ([6b7aa71](https://github.com/opencadc/canfar/commit/6b7aa71a3ff69c06e2110e53e662d2abdfdd135e))
* **api:** httpx error catching hook now re-raises the errors rather than execessive printing in stdout ([827205f](https://github.com/opencadc/canfar/commit/827205f92922be7b0c71eaf4f0a0a6bd24c739b0))
* **api:** updated context, images, overview with httpx ([391e857](https://github.com/opencadc/canfar/commit/391e85732dc324b1d2dee51c4d46d558e5d7d72f))
* **attestation:** added attestation for dockerhub container image ([0ff4ba2](https://github.com/opencadc/canfar/commit/0ff4ba2b321d61483325018d42f39c97d22eb3cb))
* **auth, config, http:** refactor imports and clean up default handling in models ([6095a09](https://github.com/opencadc/canfar/commit/6095a09b3a94a01ac509dc3f8b9937c5d754c472))
* **auth, config, models:** refactor authentication handling and improve configuration properties ([aaa8c61](https://github.com/opencadc/canfar/commit/aaa8c618dd4c9de6314437a170e33d5f63328ced))
* **auth:** added comprehensive login support ([bd11fe4](https://github.com/opencadc/canfar/commit/bd11fe4f27e473a7461112d4f9e881bf6858dbb7))
* **auth:** default x509 cert expiry is now 30 days, similar to cadc-get-cert ([f0bd2a7](https://github.com/opencadc/canfar/commit/f0bd2a70b1987c971f94970501b123dd61505ded))
* **auth:** improve login flow and server selection logic ([18b8d6d](https://github.com/opencadc/canfar/commit/18b8d6d881e5d70b9ee9f728a982ba13034b8fe6))
* **auth:** oidc auth now properly displays qr code and manual links before trying to open webbrowser ([1c756f9](https://github.com/opencadc/canfar/commit/1c756f954c7d4c492ef036377886447456502458))
* **auth:** x509 expired now return True when there is no cert to be found ([2ab7141](https://github.com/opencadc/canfar/commit/2ab71416106aa107d06c773e3af641eba387f95d))
* **auth:** x509 now has better exception handling ([a4469b3](https://github.com/opencadc/canfar/commit/a4469b3282fc32c3bc2e4dae5fd11e8dda89c3c3))
* **badge:** update to codeql bagde url ([c95b6e0](https://github.com/opencadc/canfar/commit/c95b6e075c8c81f079bca7936940da01645f04a7))
* **ci:** fix to edge container build ([59924bd](https://github.com/opencadc/canfar/commit/59924bd8193f609ec2e958eea59a333469d41de3))
* **ci:** improved secret cleanup ([990c5a1](https://github.com/opencadc/canfar/commit/990c5a1e461843db681417bb229bcb51c13d8aed))
* **cleanup:** comments ([8a1a078](https://github.com/opencadc/canfar/commit/8a1a0785232c404b5b0b68cbd4b8b0349d09a34c))
* **cli:** added a new aliases section to cleanup the l&f of the cli ([6165575](https://github.com/opencadc/canfar/commit/6165575887826b0acf8dc8e2f59f21b08e946606))
* **cli:** added new aliases for list and create, fixed added `Terminating` state for Status models ([a7e946d](https://github.com/opencadc/canfar/commit/a7e946de8730a23609439bdb52a227ae576eaafa)), closes [#103](https://github.com/opencadc/canfar/issues/103)
* **cli:** auth now search for dev registries only when running with --dev flag ([c490b46](https://github.com/opencadc/canfar/commit/c490b469cf7a0152c38b4c993a5d8d93c0e9d382))
* **cli:** config - added path ([30f2617](https://github.com/opencadc/canfar/commit/30f26178f8ead4286f14dbcc77095d9323198e7b))
* **cli:** create options cpus changed to cpu ([05081ed](https://github.com/opencadc/canfar/commit/05081ed6b528e0688f5a42a1fa514672cea7582b))
* **cli:** deprecated skaha & cf as entrypoints ([6ea71de](https://github.com/opencadc/canfar/commit/6ea71dec27e8f81505f1db3e525b9e5357553bf0))
* **cli:** desktop-app info problems ([6b37351](https://github.com/opencadc/canfar/commit/6b37351a3adab0ca7f6edc2ef8f46d94620b9c0c))
* **client, overview:** refactor base URL handling to use 'url' attribute instead of 'server' ([b429820](https://github.com/opencadc/canfar/commit/b429820807398c55b9b83f128a79f51f893d9c64))
* **client:** added fix for better printing of erorr msgs ([72dd666](https://github.com/opencadc/canfar/commit/72dd666e8d2e2aa9f4ae7e4ab1d11fe59926d197))
* **client:** changed to the default and max values of parallel conns ([ce552bf](https://github.com/opencadc/canfar/commit/ce552bff74602c3525154a5ef4308d9291e9cc53))
* **client:** deprecated client.verify since it no longer affects any logic ([9eed6e9](https://github.com/opencadc/canfar/commit/9eed6e95db5eadc45ed084bde5eab1cdab7ca727))
* **client:** fixed annotation issues for client, asyncClient ([889a6a8](https://github.com/opencadc/canfar/commit/889a6a8f9072cf663c10d648248e0a2928ba8873))
* **client:** http client now properly adds the refresh hook before the expiry hook ([b340308](https://github.com/opencadc/canfar/commit/b340308bdb0b092d010da5a4486c4aaa6b0fe7d9))
* **client:** the skaha client on performs x509 checks when creating the clients ([b6c3b80](https://github.com/opencadc/canfar/commit/b6c3b80fa84d990995496aa695bc7ad7d51f875b))
* **cli:** fetch response model, utilization calc ([266b8eb](https://github.com/opencadc/canfar/commit/266b8ebf4b45bca59a11755452ba6d7957fd2cfb))
* **cli:** fetch response, now only inits startTime & expiry time to now, if it cannot parse the input timestamps ([79ea7f4](https://github.com/opencadc/canfar/commit/79ea7f43bc9cf6d622237fb74f86b1c091e06a73))
* **cli:** fetchResponse model relaxed for expireTime ([b082632](https://github.com/opencadc/canfar/commit/b082632ece5397f15b4ed302cbcbbdb8acf5268e))
* **cli:** fix for stats output print statement ([856df95](https://github.com/opencadc/canfar/commit/856df95171ae433bc5a5d6759a59d7ccc2a549b2))
* **cli:** fixed the max request sizes in stat output ([1f55f1e](https://github.com/opencadc/canfar/commit/1f55f1e01e0d7a35ad4093c6a10cf614165aa002))
* **cli:** fixed version selection issue on login ([3349c5b](https://github.com/opencadc/canfar/commit/3349c5b887640df762c9db56ccb7fa127dff6698))
* **cli:** fixed version selection issue on login ([79f3ca8](https://github.com/opencadc/canfar/commit/79f3ca8a133e288b1285d3416b3e4229cee00582))
* **cli:** numerous fixes for general look and feel, updated usage and help to be more descriptive ([ea59085](https://github.com/opencadc/canfar/commit/ea59085b359d040cc219d5e76680b354d9ad593b))
* **cli:** ps,list,ls are now sorted by startTime ([fdf34ed](https://github.com/opencadc/canfar/commit/fdf34edc957545cf2f74eb4887b51b7099a38f2d))
* **cli:** relaxed fetch response requirements further ([1ea157c](https://github.com/opencadc/canfar/commit/1ea157c40b719d7c588154c067c19725aabea6c6))
* **cli:** relaxed FetchResponse model requirements ([3801578](https://github.com/opencadc/canfar/commit/3801578d7717eaca3505ea3232a0f667aa715fcf))
* **cli:** relaxed requirements for fetchResponse ([0856e76](https://github.com/opencadc/canfar/commit/0856e765da79ade7ece6bef2536d2f9a63dd3c3f))
* **cli:** remove canfar list, and canfar rm as aliases due to conflicts with linux commands ([e1a4742](https://github.com/opencadc/canfar/commit/e1a47421e18ed749ab10b11210ff3252d2086488))
* **cli:** stats now report usage instead of requested, and the output is much more aligned with the platform ui ([71662ed](https://github.com/opencadc/canfar/commit/71662ed823bac049d1d1d97458a68fa59a2d523f))
* **cli:** updated the discover logic to be cleaner ([ebff177](https://github.com/opencadc/canfar/commit/ebff177eab097de019cc13bb7876abf59b850762))
* **contribution:** updated guidelines ([bc5400e](https://github.com/opencadc/canfar/commit/bc5400e9b2901d76a53c502d10688bf7f9361dfa))
* correct typos and misleading statements in release notes ([d89cdca](https://github.com/opencadc/canfar/commit/d89cdca8a41d8a1e5db446ba10453f7dc84833fd))
* **dockerfile:** fix to stage names ([f46b081](https://github.com/opencadc/canfar/commit/f46b081dc6d9e7013e23f99e5e4e41e755dac81a))
* **docker:** fix for docker build due to uv path install changes ([00fd5de](https://github.com/opencadc/canfar/commit/00fd5de260793d00b33d65216058c94854e73133))
* **docs:** added community landing page ([03236f7](https://github.com/opencadc/canfar/commit/03236f7ba1ce9812e0b346c9853981b71ac5929b))
* **docs:** added ico, logo and fixed docker link to harbor ([d73b7c6](https://github.com/opencadc/canfar/commit/d73b7c6720ee1b22730abad6e1d627b4cd43bd2e))
* **docs:** changed the location of legacy docs ([0ef7e43](https://github.com/opencadc/canfar/commit/0ef7e436de5e892a7a3e08c28c6f67ffc6b215ea))
* **docs:** cli ([a24287d](https://github.com/opencadc/canfar/commit/a24287da0386f8c6f83ac84874f294790e26aafa))
* **docs:** formatting ([62ca659](https://github.com/opencadc/canfar/commit/62ca659b5043af7b3294e937815a6e14ed1aa0a0))
* **docs:** improve docstrings for clarity and consistency across authentication modules ([48599d3](https://github.com/opencadc/canfar/commit/48599d3dd683d68af242b433e339a2018f382f93))
* **docs:** improve formatting of docstring for gather function parameters ([9807194](https://github.com/opencadc/canfar/commit/980719411abdcc2c67df00dd6ca3419e0f822424))
* **docs:** remove slow tests details and clarify slow test marking criteria ([18999b7](https://github.com/opencadc/canfar/commit/18999b74bf652eb6eefbd4887b9128854db15250))
* **docs:** updated doc/status/badge links ([6efed00](https://github.com/opencadc/canfar/commit/6efed008e292c557cbf44f7f1c3ca2113f3d14af))
* **docs:** updated legacy docs with link fixes and moved around the toc ([662b9bd](https://github.com/opencadc/canfar/commit/662b9bdf68c4cf7b99fe6bb7b6b2f97841da3d16))
* **docs:** updated main page based on feedback ([96faabf](https://github.com/opencadc/canfar/commit/96faabfa711d2d254bf9a50192368412076de90b))
* **docs:** updated release notes and community reorg ([46b819a](https://github.com/opencadc/canfar/commit/46b819ae687eb4f3d18bbfbd4835c08dc84e4d3c))
* **docs:** updated test architecture docs ([4c32ef8](https://github.com/opencadc/canfar/commit/4c32ef8ee4ac7ddfdab5b5428c5b9748e8f7a460))
* **gha:** fix for gh-pages push ([27aa8f8](https://github.com/opencadc/canfar/commit/27aa8f816575d41b060aec947b8824ee5322f25b))
* **github-actions:** added fixes for release deployments ([dc1b03d](https://github.com/opencadc/canfar/commit/dc1b03d5151f9b839eceb0ff616004efc729fa38))
* **github-actions:** added path restrictions for workflow triggers, reduced permissions for build flows ([1220765](https://github.com/opencadc/canfar/commit/12207651d6f901ec4bd1820cfeb5f3cdf7edb0a1))
* **github-actions:** fix for disabling pypi release ([078176a](https://github.com/opencadc/canfar/commit/078176add980dd72ad168457e41a0258914ea4e3))
* **github-actions:** migrated worklows to be under opencadc/canfar ([0f267f5](https://github.com/opencadc/canfar/commit/0f267f5accd2fa42f8bba19a1aa1af2de8df84da))
* **github-actions:** possible fix for deployment action ([41e1886](https://github.com/opencadc/canfar/commit/41e1886e200a93f23b251259cf7b25192baa5445))
* **github-actions:** release actions now checkout tag_name ref for code ([ebffafe](https://github.com/opencadc/canfar/commit/ebffafe6d11149d8fc05b9a4787dce16923f9c76))
* **httpx:** updated httpx hook and tests ([f0f24e5](https://github.com/opencadc/canfar/commit/f0f24e5d1bdf1d15a1bdefdb4f43d8e96486b41c))
* **httpx:** updated httpx hook and tests ([7a3621d](https://github.com/opencadc/canfar/commit/7a3621df72303985c1f4a2788dcc313895535762))
* Implement httpx error logging hooks and client integration ([fee71c2](https://github.com/opencadc/canfar/commit/fee71c287a7970cfad1f3db3cd1f12766f716fe1))
* **import:** fix for ruff TypeChecking import error ([6b5aa6f](https://github.com/opencadc/canfar/commit/6b5aa6f396837714be37afd78cdf2bef53fb779f))
* **init:** added CERT_PATH as module global ([bb4642d](https://github.com/opencadc/canfar/commit/bb4642d434f532baa9f96c1acaa64f3f00105466))
* **lint:** major improvements to standards ([264b9b5](https://github.com/opencadc/canfar/commit/264b9b5b73bea1bee4e077004e8c6f6057c97556))
* **log:** fixed a missed f-string ([bf31015](https://github.com/opencadc/canfar/commit/bf31015a8f3e224eb46b576d8c03450cc821f735))
* **logging:** moved all modules to use the new logging facility ([e05399f](https://github.com/opencadc/canfar/commit/e05399fb848251aa0f309f14615236a833944559))
* **models:** added `Failed` as a status ([ef2c34e](https://github.com/opencadc/canfar/commit/ef2c34e8fafe084ad5a12d53d6b3a7d8538c14e3))
* **models:** added desktop-app and contributed to allowed kinds ([2b8514f](https://github.com/opencadc/canfar/commit/2b8514f432dccd7e971fa3401b53f20d270f07d0))
* **models:** added logging ([514fda2](https://github.com/opencadc/canfar/commit/514fda226a5167ed200b63f0e0bfab06901f4683))
* **models:** create.spec model used in session.create now expects env to be None by default ([c34b110](https://github.com/opencadc/canfar/commit/c34b110fba0e8a84d5e811bc55060fb7a370f6b5))
* **models:** CreateSpec ([f4cd04f](https://github.com/opencadc/canfar/commit/f4cd04fd83cd2fdd667a01f4d1fb086efa800825))
* **models:** createSpec model now outputs kind with alias type ([3184d5c](https://github.com/opencadc/canfar/commit/3184d5c8df740d04b652fa94282682de9084b8d3))
* **models:** fixes model import errors for pydantic ([fd264d4](https://github.com/opencadc/canfar/commit/fd264d410544b1896bc4857fec44f95c1f77b7f2))
* **models:** models no longer search for SKAHA_REGISTRY_[USERNAME|SECRET] from environ, this will be supported in future releases with a comprehensive environment variable support accross all configurable variables ([a1702c9](https://github.com/opencadc/canfar/commit/a1702c90c1b735ab329b7eedbdabc5811a0eb915))
* **models:** typo ([4c7dbe6](https://github.com/opencadc/canfar/commit/4c7dbe6159fb90b9e798a5b293a3877ac3855fe3))
* **models:** update server fields to allow None values and adjust default handling ([84b9c5d](https://github.com/opencadc/canfar/commit/84b9c5d982109a36de9f8ba0f383257c10aadeee))
* **models:** updated checks for session kind ([a8317f4](https://github.com/opencadc/canfar/commit/a8317f41fa7f59b50d9fb0f7b52bb0a1aafc117d))
* **models:** updated client auth and reg models ([b1c3f2b](https://github.com/opencadc/canfar/commit/b1c3f2bb3d923c62600eeae02e19f9a268fc646c))
* **models:** updated client config model for better backwards compatibility ([e10f007](https://github.com/opencadc/canfar/commit/e10f0079c036232bc108b970238754be59bbbf1a))
* **models:** x509 now does a lazy, rather than an eager check for cert path ([eb16f76](https://github.com/opencadc/canfar/commit/eb16f76b37d17b90963c87327e053e07dfd02058))
* **model:** updates to default config to add auth tracking offered by the upstream server ([52e291e](https://github.com/opencadc/canfar/commit/52e291ed8d3e57471e6180d7033d4524b71785ca))
* **mypy:** setting extra checks to true ([0a29305](https://github.com/opencadc/canfar/commit/0a29305d8ea88115db535c4655529b17e73f4f58))
* **oidc:** streamline OIDC imports and update token expiry handling ([ff0b62d](https://github.com/opencadc/canfar/commit/ff0b62d43ecdbbbff13b958da369b0ce6254ac4b))
* **overview:** baseurl fix ([4bcb8f4](https://github.com/opencadc/canfar/commit/4bcb8f4f4095790fe215c22b3389296d52f2fad6))
* **pre-commit:** add autofix argument to pretty-format-json hook ([fddeb54](https://github.com/opencadc/canfar/commit/fddeb549527b2fe161a3e4f7e9eedf33a3def8c4))
* **pre-commit:** added jwt to mypy ([f787507](https://github.com/opencadc/canfar/commit/f7875070c35f1cbbfda33b1d1716896524edf9b0))
* **pre-commit:** cleanup ([abb0839](https://github.com/opencadc/canfar/commit/abb083980a90018d244ce0e4a91ecc363597f2e4))
* **pre-commit:** updates ([fa1b1c4](https://github.com/opencadc/canfar/commit/fa1b1c49465899c3db08f1669b2a468905291b1f))
* **pyproject:** fixed toml file with bad license key ([ac1ffb6](https://github.com/opencadc/canfar/commit/ac1ffb620ae4fbfabcbd5c136f192d56949ba29b))
* **readme:** codeql bagde url ([197a6eb](https://github.com/opencadc/canfar/commit/197a6eb2ccbcb1451d5ce0fd15672e80dd9d87d6))
* **registry:** added keel-dev to discoverable registeries ([78ccbe6](https://github.com/opencadc/canfar/commit/78ccbe656fd1d6decd34ff625b46402a3c5fb6b3))
* **registry:** added swedish skaha server ([cfad0ef](https://github.com/opencadc/canfar/commit/cfad0ef49b076355b0491037fe3557d1aaace975))
* **registry:** fix for testing to include keel-dev ([dcf3cda](https://github.com/opencadc/canfar/commit/dcf3cdaa4177f5c48d9f908811d9841d4ad64367))
* **release-please:** reorder package-name and release-type fields for clarity, and autofix for json formatting ([fddeb54](https://github.com/opencadc/canfar/commit/fddeb549527b2fe161a3e4f7e9eedf33a3def8c4))
* remove image link ([a5c9766](https://github.com/opencadc/canfar/commit/a5c976603de755a13b6c950d9720c12807571b01))
* **security:** fixing logging of sensitive info ([07ff1d0](https://github.com/opencadc/canfar/commit/07ff1d0e26881b308673d4d181cfd0346eb27047))
* **security:** improvements to assertion checks ([2ea1108](https://github.com/opencadc/canfar/commit/2ea11088d2879918d653dd1c7bd8eaf2ceff24d6))
* **security:** private init ([0fada02](https://github.com/opencadc/canfar/commit/0fada023ce59c2a30001a9486964309616eb67b5))
* **security:** removed secret info ([dccb1c2](https://github.com/opencadc/canfar/commit/dccb1c241006109bc9cea6a7cea949854135915e))
* **security:** restricting ssl context to use TLSv1.2 at a minimum ([09654d0](https://github.com/opencadc/canfar/commit/09654d01d4fbd3092930fa82ef87d504ca4583c0))
* **security:** X509 certs are checked if valid before first conn. to server ([08327a9](https://github.com/opencadc/canfar/commit/08327a9ea233ed67084f5a1fd6347f919111aea5))
* **session:** events now returns None, when verbose=True ([1b01dd6](https://github.com/opencadc/canfar/commit/1b01dd6cfb5972d6476a297679f341e6b00e1bd2))
* **session:** fixed kind translation for session.create, increased max replicas limit to 512 ([9bfe357](https://github.com/opencadc/canfar/commit/9bfe3575fb78209df546886d08654874799c7b07))
* **session:** fixed set env in session.create ([00b67ac](https://github.com/opencadc/canfar/commit/00b67ac1c834439596e481e0a5db17c33f9d7290))
* **session:** fixed sync log output when verbose is True ([6ac63f9](https://github.com/opencadc/canfar/commit/6ac63f9e1a13d7c31d3e0626ae638bb40ed27650))
* **session:** improved docs, better testing logic to await async sleep ([e54b9af](https://github.com/opencadc/canfar/commit/e54b9af2e011692250e11efb1abf0be6ce53e40b))
* **session:** solidified the skaha async session api, moved common query building logic to utils.build ([3f11aee](https://github.com/opencadc/canfar/commit/3f11aeea5b8ea3617a7d6eed4b4d86863ce4f856))
* **skaha-client:** deprecated verify field ([a70c4b4](https://github.com/opencadc/canfar/commit/a70c4b494f1ef54bb78e0d0689034a2ed614217b))
* **style:** lint ([248565f](https://github.com/opencadc/canfar/commit/248565f2c48a4d1d220a2f4c5d302b812af5d422))
* **tests:** consolidated registry tests ([80ad530](https://github.com/opencadc/canfar/commit/80ad530646b89c39e67215e1728179035ec7a124))
* **tests:** ensure newline at end of file in test_servers_mixed_status ([b50349e](https://github.com/opencadc/canfar/commit/b50349eb03148ff00afc6ff8062a887c3b68eb16))
* **tests:** fix for comparing float values ([f391833](https://github.com/opencadc/canfar/commit/f3918331f67cba6d4fa57ad6aef85d5804433be4))
* **tests:** fix for stdout ([6c25d3e](https://github.com/opencadc/canfar/commit/6c25d3e816a969954fda46d7edf765627182d685))
* **tests:** fixed issue with session tests ([d004fde](https://github.com/opencadc/canfar/commit/d004fde6b9cf17cf49bac833151d2fc5945486d6))
* **tests:** fixed issues with codecov tokens ([07f87d9](https://github.com/opencadc/canfar/commit/07f87d984959501329dcca1e6ee7ed83f14c3f1a))
* **tests:** for bad filenames ([f0f4831](https://github.com/opencadc/canfar/commit/f0f483118dd97038ce811b6b0d6f846323c675ac))
* **tests:** import ([54ed5fc](https://github.com/opencadc/canfar/commit/54ed5fc492375a21292c556fb162542d90f5fc0f))
* **tests:** refactor authentication tests to use updated model attributes and improve structure ([8cfa73f](https://github.com/opencadc/canfar/commit/8cfa73ff536d8526c36474fe53a7032192d788b3))
* **tests:** removed not needed tests ([d5be89c](https://github.com/opencadc/canfar/commit/d5be89c87bbfdbc40f07237a91ff3cd3dddb1540))
* **tests:** removed now redundant test ([651793f](https://github.com/opencadc/canfar/commit/651793ff14ba6435310a06285d0beaf5498a96f8))
* **tests:** removed now redundant test ([c6b519c](https://github.com/opencadc/canfar/commit/c6b519c3beb31fa2b525fdf064ad4843a83aafa9))
* **tests:** stdout related errors ([e262eb3](https://github.com/opencadc/canfar/commit/e262eb3c7323180d67f8815995526cc9ca7347c4))
* **tests:** tmp filename ([1dd4477](https://github.com/opencadc/canfar/commit/1dd4477df330074d98645ce38fe4cedf05c317d6))
* **tests:** update mock path mkdir lambda to accept arbitrary arguments ([2939796](https://github.com/opencadc/canfar/commit/29397961baf9f0ac4d7640b488dd094349191738))
* **tests:** update URL validation tests to reject 'sftp' scheme ([9117701](https://github.com/opencadc/canfar/commit/9117701bfdf963ce2bf86f4bd0b107b3f026c737))
* **tests:** updates ([53a0a7e](https://github.com/opencadc/canfar/commit/53a0a7e461d1b64d130e968f0e8716c232519b8d))
* **utils:** crypto fix for generating funny names :D ([2eff101](https://github.com/opencadc/canfar/commit/2eff101998c927ce62fed6c414291a4af412e44a))
* **utils:** fixed logging x2 issue ([7e218df](https://github.com/opencadc/canfar/commit/7e218df82d7b97087a84ad8ea0ee621a029363e3))
* **utils:** vosi ([c925e5a](https://github.com/opencadc/canfar/commit/c925e5ae3b0019f5249a6b09b97d455215030475))
* **wip:** lint/style/type-hinting ([ced042d](https://github.com/opencadc/canfar/commit/ced042d425d657bbfb1e7375305aebdd304cb855))
* **x509:** fixes for handling unintialized expiry ([76e7523](https://github.com/opencadc/canfar/commit/76e7523344d903c72e4db272d11c1ad526769312))
* **x509:** updated x509 auth utils to be all colocated and updated tests ([9e5e7c6](https://github.com/opencadc/canfar/commit/9e5e7c6553389ac96d8eb018472c189ef60dc4f9))


### Documentation

* add CanfarSP 2025.1 release notes to homepage ([86b1a32](https://github.com/opencadc/canfar/commit/86b1a328f33b04ce91dedd578e42222199e1d5af))
* add detailed technical information and links to release notes ([003b8a5](https://github.com/opencadc/canfar/commit/003b8a5b16c430c065e27487230282d833834f2c))
* **api:** added better explanation for flexible mode resources ([a153418](https://github.com/opencadc/canfar/commit/a1534180307d26b2c2c6378ae51f7847d9068294))
* **asyncSession:** added docs ([a8be7fc](https://github.com/opencadc/canfar/commit/a8be7fc540c35f85d24b16f233ef46107302ac5a))
* **auth:** added auth and context docs ([65d3c2e](https://github.com/opencadc/canfar/commit/65d3c2ef5dcd3150c5aec07f5b801cb530272c9b))
* **bug-reports:** added issue template and docs for reporting bugs ([1e177ea](https://github.com/opencadc/canfar/commit/1e177ea5eee695a103d6b359f38d90626d1166a0))
* **cleanup:** links and repeated flexible session info ([3080f11](https://github.com/opencadc/canfar/commit/3080f117e2af7720c6714f1d63e1706cdb417429))
* **cli:** added docs ([9a7f20a](https://github.com/opencadc/canfar/commit/9a7f20a5b9b48608d246047692bcf3309ed947fd))
* **client:** updated class docstring ([5531c6f](https://github.com/opencadc/canfar/commit/5531c6f3794312a1fac64ffbed2f4e20033803c2))
* **client:** updated client documentation ([74e64ec](https://github.com/opencadc/canfar/commit/74e64ec5d8bf92a9f1a9eeacf75e2ed11526b890))
* **client:** updates ([3db735b](https://github.com/opencadc/canfar/commit/3db735b8f4b94e9f0dccfc6717c68e6ebf6fdee1))
* Complete documentation cleanup and integration ([c36a599](https://github.com/opencadc/canfar/commit/c36a5998e7335c3d2bc162a80ceaa9a3d677971f))
* comprehensive review and updates across user guide sections ([0e503c0](https://github.com/opencadc/canfar/commit/0e503c0312fbf44235dc1cdd23993e73bfcac5e6))
* **contributing:** add note on alternative tooling for dependency management ([f7683db](https://github.com/opencadc/canfar/commit/f7683db3d5886bdee25bf33aade192ae797f63c5))
* **css:** updated canfar logo ([7bdbd75](https://github.com/opencadc/canfar/commit/7bdbd75fc86c0141ab6c1a702dde2da687b33779))
* **doi:** updated formatting of the doi details section ([6133c1a](https://github.com/opencadc/canfar/commit/6133c1a3338bf4ad2e0aaf4c991a9a378992ec10))
* **events:** added session.events docs ([7540062](https://github.com/opencadc/canfar/commit/7540062a53f480555c8e38253a34d2dd6c8484db))
* **flexible:** added docs for flexible session support in cli, client and concepts ([dfbdf1d](https://github.com/opencadc/canfar/commit/dfbdf1d10a336806719cc0f2a8b35f86f128c13b))
* **github-actions:** changed the workflow name ([868e114](https://github.com/opencadc/canfar/commit/868e1147e7a32c69d92cc325db7b3074feeace31))
* **helpers:** updated docs for distributed.chunk and distributed.stripe usage ([a8c15a0](https://github.com/opencadc/canfar/commit/a8c15a087cbc601bdebbceb311d0216a1976cb06))
* **helpers:** updated docs to be better for advanced examples ([4eb7558](https://github.com/opencadc/canfar/commit/4eb7558f297b57a1d1ba2e2dee62432e3acd2ef6))
* **hyperlinks:** fixed after docs reorg ([4301283](https://github.com/opencadc/canfar/commit/43012839248851b0e1e591c7d28f81f3db29a3ee))
* **index:** typo fixes ([bc637c5](https://github.com/opencadc/canfar/commit/bc637c5b0e8e05b17d768e8a7cb7b9fb9dd766ab))
* **index:** updated the landing page ([e7dbac2](https://github.com/opencadc/canfar/commit/e7dbac2049e4bc9e24886c83d1d971c04119c0a8))
* **index:** updates ([a3c2e2e](https://github.com/opencadc/canfar/commit/a3c2e2e12a9d6311f0a7541c2293749df52138bc))
* **landing-page:** added publications and moved some things to footnotes ([6f09786](https://github.com/opencadc/canfar/commit/6f097865f773cb93554feedd81b87343e8c32034))
* **landing-page:** added publications and moved some things to footnotes ([afc2336](https://github.com/opencadc/canfar/commit/afc2336d576b05116540958e73a0199d2755b612))
* **landing-page:** clean up ([8ac0080](https://github.com/opencadc/canfar/commit/8ac0080238780fac9bc01c775b76ce1cf6b9e1f9))
* **landing-page:** cleanup and dyamic links ([41f5aef](https://github.com/opencadc/canfar/commit/41f5aeffa596884c7f360409d989b200506a01b8))
* **landing-page:** cleanup and dyamic links ([f37887b](https://github.com/opencadc/canfar/commit/f37887be9ece7da256b6bd7a0843ff068ef335ac))
* **pacakge:** major updates for docs, merged in science container docs ([3b9c12a](https://github.com/opencadc/canfar/commit/3b9c12ac3861aba5441ef7402cb0500a51acd983))
* **release-notes:** CSP 2025.1 ([d3ed86a](https://github.com/opencadc/canfar/commit/d3ed86a0ac1b4f78889ee494fc747c936304e564))
* **release-notes:** fixes ([627ee43](https://github.com/opencadc/canfar/commit/627ee43983cbd7a8bbdeec47cbdfe6a6a5d3afe8))
* **session:** docstring ([7189052](https://github.com/opencadc/canfar/commit/7189052f0727ed5937072bb56d6942bf54583fd3))
* **sessions:** added docs for destroy_with fucntionality ([afd0a11](https://github.com/opencadc/canfar/commit/afd0a1115dfd10535aa9cee9decda22136f6f10f))
* **sessions:** consolidate and add session images for notebook, carta, firefly, desktop, transfer_file; fix image paths ([a22d435](https://github.com/opencadc/canfar/commit/a22d4351add12d18f4e3ea3767600d0f079b7631))
* **session:** updated docs for session and async sessions ([7e49fef](https://github.com/opencadc/canfar/commit/7e49fef963dd536b2592b73b9c8d091cf0668984))
* **skaha:** update ([e40bad4](https://github.com/opencadc/canfar/commit/e40bad403b82e743acaf35b53d5180139241b47c))
* small text chagne ([835dc6c](https://github.com/opencadc/canfar/commit/835dc6ca66498daa620e62f25bebc672864c8e2e))
* **style:** updates ([e886d77](https://github.com/opencadc/canfar/commit/e886d77253d9b52f43bd5ab3d4c826b1d8a591c3))
* **tests:** updated info about slow tests ([a4401a3](https://github.com/opencadc/canfar/commit/a4401a3ef7680f5b23ddc9bc7a0a8ce6dda156e2))
* update for new registry authentication ([683d6b6](https://github.com/opencadc/canfar/commit/683d6b6ee543fe0a2630e8473cf3e6096a6421bc))
* **updates:** all over, work-in-progress ([8ea1cce](https://github.com/opencadc/canfar/commit/8ea1cced8474ed2be7f6ea92552f306a7cc4a18f))
* **updates:** docs ([c61fecd](https://github.com/opencadc/canfar/commit/c61fecd574dc0db2e7a8b36120b5539416b6bdbe))
* **updates:** site config + token support ([54d6ed9](https://github.com/opencadc/canfar/commit/54d6ed92285a44421450e1139d5f22e62c863694))
* **user-guides----documentations:** add legacy index and pages; update guides link; ([0867c96](https://github.com/opencadc/canfar/commit/0867c9620692967224428e01d8afe2eb5389b881))

## [0.8.0](https://github.com/opencadc/canfar/compare/v0.7.0...v0.8.0) (2025-08-08)


### Features

* **auth:** add HTTPx authentication hooks for token refresh ([489066d](https://github.com/opencadc/canfar/commit/489066d560d883f1bad77521e6fa5a02e754b494))
* **auth:** add OIDC authentication hooks for automatic token refresh ([bc4596f](https://github.com/opencadc/canfar/commit/bc4596fdad62db016a7cc81f00150a5fd2e85150))
* **auth:** added oidc device flow logic ([1013cf5](https://github.com/opencadc/canfar/commit/1013cf551dceaafeeed25a2e1fdd11a8c375c9d5))
* **auth:** added x509 cert get logic ([657a97d](https://github.com/opencadc/canfar/commit/657a97de3c455e8ab26c1eb84a4dd794f4ebd5eb))
* **auth:** implement async and sync OIDC token refresh functions ([b43b05f](https://github.com/opencadc/canfar/commit/b43b05f60c70c8c95d2b4e9e6052df44b2e35d59))
* **auth:** server info is now saved for each auth config ([1788c1e](https://github.com/opencadc/canfar/commit/1788c1e35a93142b47a20c2d71c5f8609a40d05b))
* **cli:** added `skaha open` command to open sessions in a web browser. Made skaha info more readable ([c932187](https://github.com/opencadc/canfar/commit/c932187838c8c2f2a544dbde396ea79b484b661e))
* **cli:** added auth cmds: list, switch, rm & purge ([6ab0bd8](https://github.com/opencadc/canfar/commit/6ab0bd8c15c14fdbd5ada3c75bf68af022e7c186))
* **cli:** added entrypoing cf ([cf3fce8](https://github.com/opencadc/canfar/commit/cf3fce8dc49fc7c763bab218dd896a0ff22bb414))
* **cli:** added feat to auto discover skaha servers ([46eb565](https://github.com/opencadc/canfar/commit/46eb565e00e3bf4ff95020d87f15a93d64f16d4a))
* **cli:** added list, ls to skaha ps as aliases ([c88eb6a](https://github.com/opencadc/canfar/commit/c88eb6ab7369dd88a3e7b27e58a9c751f403e917))
* **cli:** added support for using the CLI as canfar ([5051af1](https://github.com/opencadc/canfar/commit/5051af190e188d2231d9aea98056b52d2eb65725))
* **client:** add expiry property and enhance SSL context handling for authentication ([cb6261a](https://github.com/opencadc/canfar/commit/cb6261aaad67126c32ac350de42777ea8ae21d6f))
* **client:** enhance SkahaClient documentation and improve authentication handling ([1e6b770](https://github.com/opencadc/canfar/commit/1e6b7708d009a207ccf60ee8aaa233df26f8ef97))
* **client:** significant improvements to the base skaha client to support context managers ([a197553](https://github.com/opencadc/canfar/commit/a19755376984a338e8ea56d73f9bec71463c7a34))
* **cli:** work-in-process ([2e646ab](https://github.com/opencadc/canfar/commit/2e646ab2586701f908d78844f94a3bc41b0c6a65))
* **config:** updated auth config to provide valid & expired checks for all auth types and added tests ([4dc6929](https://github.com/opencadc/canfar/commit/4dc6929b7538d3a230a9c1d4c3a134ec9835ec7c))
* **discover:** added functionality to discover skaha servers from registries and also added tests ([5857772](https://github.com/opencadc/canfar/commit/5857772563d354ad0ad5a90c0620b4689f904b54))
* **exceptions:** added skaha exception classes ([0651191](https://github.com/opencadc/canfar/commit/0651191ace890b489af64af6cd49cd892871fe38))
* **garble:** added fernet and rot13 ciphers to encrypt/obsfucate sensitive info ([7204879](https://github.com/opencadc/canfar/commit/72048791e297c46cd4a2d738ae4a25dc545348ff))
* **helpers:** added code to to split tasks for large scale processing ([6ffe5cb](https://github.com/opencadc/canfar/commit/6ffe5cb3328628f3782477d2927b2b458e477bc8))
* **hooks:** added cli tool typer hook for multiple command aliases ([6c5bc15](https://github.com/opencadc/canfar/commit/6c5bc150f969bf49edd14273a4aaef80f31fa57b))
* **logging:** added comprehensive rich based logger for the project ([a48c520](https://github.com/opencadc/canfar/commit/a48c520390db965825a0053722789cdb31812dab))
* **models:** added http models for the client ([0679e8f](https://github.com/opencadc/canfar/commit/0679e8f86055f01a4e54b4c63fe8e77ddc8d88b6))
* **models:** all client models have been moved to skaha.models ([a07c676](https://github.com/opencadc/canfar/commit/a07c6760ff824a6dcc647a67be2a9abcc27cf52d))
* **oidc:** added tests and made the oidc auth flow async ([0059e12](https://github.com/opencadc/canfar/commit/0059e128015e737ec3f008bf01afb5aa2b667392))
* **tests:** add comprehensive tests for OIDC authentication and HTTPx hooks ([be7fb50](https://github.com/opencadc/canfar/commit/be7fb505127cfa2496a852316e3601520cc27d37))
* **types:** added mode, which reflects the auth type of the client ([5781e4a](https://github.com/opencadc/canfar/commit/5781e4ad2c39be0faea78a6a814bb58c0d8cec79))
* **types:** updated to the auth data model ([7f293c4](https://github.com/opencadc/canfar/commit/7f293c43a1a028be38a27787a44f1d781580acc7))


### Bug Fixes

* **auth, config, http:** refactor imports and clean up default handling in models ([6095a09](https://github.com/opencadc/canfar/commit/6095a09b3a94a01ac509dc3f8b9937c5d754c472))
* **auth, config, models:** refactor authentication handling and improve configuration properties ([aaa8c61](https://github.com/opencadc/canfar/commit/aaa8c618dd4c9de6314437a170e33d5f63328ced))
* **auth:** added comprehensive login support ([bd11fe4](https://github.com/opencadc/canfar/commit/bd11fe4f27e473a7461112d4f9e881bf6858dbb7))
* **auth:** improve login flow and server selection logic ([18b8d6d](https://github.com/opencadc/canfar/commit/18b8d6d881e5d70b9ee9f728a982ba13034b8fe6))
* **auth:** x509 expired now return True when there is no cert to be found ([2ab7141](https://github.com/opencadc/canfar/commit/2ab71416106aa107d06c773e3af641eba387f95d))
* **auth:** x509 now has better exception handling ([a4469b3](https://github.com/opencadc/canfar/commit/a4469b3282fc32c3bc2e4dae5fd11e8dda89c3c3))
* **cli:** added a new aliases section to cleanup the l&f of the cli ([6165575](https://github.com/opencadc/canfar/commit/6165575887826b0acf8dc8e2f59f21b08e946606))
* **cli:** added new aliases for list and create, fixed added `Terminating` state for Status models ([a7e946d](https://github.com/opencadc/canfar/commit/a7e946de8730a23609439bdb52a227ae576eaafa)), closes [#103](https://github.com/opencadc/canfar/issues/103)
* **cli:** config - added path ([30f2617](https://github.com/opencadc/canfar/commit/30f26178f8ead4286f14dbcc77095d9323198e7b))
* **cli:** create options cpus changed to cpu ([05081ed](https://github.com/opencadc/canfar/commit/05081ed6b528e0688f5a42a1fa514672cea7582b))
* **client, overview:** refactor base URL handling to use 'url' attribute instead of 'server' ([b429820](https://github.com/opencadc/canfar/commit/b429820807398c55b9b83f128a79f51f893d9c64))
* **client:** the skaha client on performs x509 checks when creating the clients ([b6c3b80](https://github.com/opencadc/canfar/commit/b6c3b80fa84d990995496aa695bc7ad7d51f875b))
* **cli:** fix for stats output print statement ([856df95](https://github.com/opencadc/canfar/commit/856df95171ae433bc5a5d6759a59d7ccc2a549b2))
* **cli:** numerous fixes for general look and feel, updated usage and help to be more descriptive ([ea59085](https://github.com/opencadc/canfar/commit/ea59085b359d040cc219d5e76680b354d9ad593b))
* **cli:** ps,list,ls are now sorted by startTime ([fdf34ed](https://github.com/opencadc/canfar/commit/fdf34edc957545cf2f74eb4887b51b7099a38f2d))
* **cli:** updated the discover logic to be cleaner ([ebff177](https://github.com/opencadc/canfar/commit/ebff177eab097de019cc13bb7876abf59b850762))
* **docs:** improve docstrings for clarity and consistency across authentication modules ([48599d3](https://github.com/opencadc/canfar/commit/48599d3dd683d68af242b433e339a2018f382f93))
* **docs:** improve formatting of docstring for gather function parameters ([9807194](https://github.com/opencadc/canfar/commit/980719411abdcc2c67df00dd6ca3419e0f822424))
* **docs:** remove slow tests details and clarify slow test marking criteria ([18999b7](https://github.com/opencadc/canfar/commit/18999b74bf652eb6eefbd4887b9128854db15250))
* **docs:** updated test architecture docs ([4c32ef8](https://github.com/opencadc/canfar/commit/4c32ef8ee4ac7ddfdab5b5428c5b9748e8f7a460))
* **github-actions:** fix for disabling pypi release ([078176a](https://github.com/opencadc/canfar/commit/078176add980dd72ad168457e41a0258914ea4e3))
* **github-actions:** migrated worklows to be under opencadc/canfar ([0f267f5](https://github.com/opencadc/canfar/commit/0f267f5accd2fa42f8bba19a1aa1af2de8df84da))
* **import:** fix for ruff TypeChecking import error ([6b5aa6f](https://github.com/opencadc/canfar/commit/6b5aa6f396837714be37afd78cdf2bef53fb779f))
* **init:** added CERT_PATH as module global ([bb4642d](https://github.com/opencadc/canfar/commit/bb4642d434f532baa9f96c1acaa64f3f00105466))
* **lint:** major improvements to standards ([264b9b5](https://github.com/opencadc/canfar/commit/264b9b5b73bea1bee4e077004e8c6f6057c97556))
* **log:** fixed a missed f-string ([bf31015](https://github.com/opencadc/canfar/commit/bf31015a8f3e224eb46b576d8c03450cc821f735))
* **logging:** moved all modules to use the new logging facility ([e05399f](https://github.com/opencadc/canfar/commit/e05399fb848251aa0f309f14615236a833944559))
* **models:** added `Failed` as a status ([ef2c34e](https://github.com/opencadc/canfar/commit/ef2c34e8fafe084ad5a12d53d6b3a7d8538c14e3))
* **models:** added desktop-app and contributed to allowed kinds ([2b8514f](https://github.com/opencadc/canfar/commit/2b8514f432dccd7e971fa3401b53f20d270f07d0))
* **models:** CreateSpec ([f4cd04f](https://github.com/opencadc/canfar/commit/f4cd04fd83cd2fdd667a01f4d1fb086efa800825))
* **models:** fixes model import errors for pydantic ([fd264d4](https://github.com/opencadc/canfar/commit/fd264d410544b1896bc4857fec44f95c1f77b7f2))
* **models:** typo ([4c7dbe6](https://github.com/opencadc/canfar/commit/4c7dbe6159fb90b9e798a5b293a3877ac3855fe3))
* **models:** update server fields to allow None values and adjust default handling ([84b9c5d](https://github.com/opencadc/canfar/commit/84b9c5d982109a36de9f8ba0f383257c10aadeee))
* **models:** updated client auth and reg models ([b1c3f2b](https://github.com/opencadc/canfar/commit/b1c3f2bb3d923c62600eeae02e19f9a268fc646c))
* **models:** updated client config model for better backwards compatibility ([e10f007](https://github.com/opencadc/canfar/commit/e10f0079c036232bc108b970238754be59bbbf1a))
* **models:** x509 now does a lazy, rather than an eager check for cert path ([eb16f76](https://github.com/opencadc/canfar/commit/eb16f76b37d17b90963c87327e053e07dfd02058))
* **mypy:** setting extra checks to true ([0a29305](https://github.com/opencadc/canfar/commit/0a29305d8ea88115db535c4655529b17e73f4f58))
* **oidc:** streamline OIDC imports and update token expiry handling ([ff0b62d](https://github.com/opencadc/canfar/commit/ff0b62d43ecdbbbff13b958da369b0ce6254ac4b))
* **overview:** baseurl fix ([4bcb8f4](https://github.com/opencadc/canfar/commit/4bcb8f4f4095790fe215c22b3389296d52f2fad6))
* **pre-commit:** added jwt to mypy ([f787507](https://github.com/opencadc/canfar/commit/f7875070c35f1cbbfda33b1d1716896524edf9b0))
* **pre-commit:** updates ([fa1b1c4](https://github.com/opencadc/canfar/commit/fa1b1c49465899c3db08f1669b2a468905291b1f))
* **registry:** added swedish skaha server ([cfad0ef](https://github.com/opencadc/canfar/commit/cfad0ef49b076355b0491037fe3557d1aaace975))
* **security:** fixing logging of sensitive info ([07ff1d0](https://github.com/opencadc/canfar/commit/07ff1d0e26881b308673d4d181cfd0346eb27047))
* **security:** private init ([0fada02](https://github.com/opencadc/canfar/commit/0fada023ce59c2a30001a9486964309616eb67b5))
* **security:** removed secret info ([dccb1c2](https://github.com/opencadc/canfar/commit/dccb1c241006109bc9cea6a7cea949854135915e))
* **skaha-client:** deprecated verify field ([a70c4b4](https://github.com/opencadc/canfar/commit/a70c4b494f1ef54bb78e0d0689034a2ed614217b))
* **style:** lint ([248565f](https://github.com/opencadc/canfar/commit/248565f2c48a4d1d220a2f4c5d302b812af5d422))
* **tests:** consolidated registry tests ([80ad530](https://github.com/opencadc/canfar/commit/80ad530646b89c39e67215e1728179035ec7a124))
* **tests:** ensure newline at end of file in test_servers_mixed_status ([b50349e](https://github.com/opencadc/canfar/commit/b50349eb03148ff00afc6ff8062a887c3b68eb16))
* **tests:** fix for comparing float values ([f391833](https://github.com/opencadc/canfar/commit/f3918331f67cba6d4fa57ad6aef85d5804433be4))
* **tests:** fix for stdout ([6c25d3e](https://github.com/opencadc/canfar/commit/6c25d3e816a969954fda46d7edf765627182d685))
* **tests:** for bad filenames ([f0f4831](https://github.com/opencadc/canfar/commit/f0f483118dd97038ce811b6b0d6f846323c675ac))
* **tests:** import ([54ed5fc](https://github.com/opencadc/canfar/commit/54ed5fc492375a21292c556fb162542d90f5fc0f))
* **tests:** refactor authentication tests to use updated model attributes and improve structure ([8cfa73f](https://github.com/opencadc/canfar/commit/8cfa73ff536d8526c36474fe53a7032192d788b3))
* **tests:** removed not needed tests ([d5be89c](https://github.com/opencadc/canfar/commit/d5be89c87bbfdbc40f07237a91ff3cd3dddb1540))
* **tests:** stdout related errors ([e262eb3](https://github.com/opencadc/canfar/commit/e262eb3c7323180d67f8815995526cc9ca7347c4))
* **tests:** tmp filename ([1dd4477](https://github.com/opencadc/canfar/commit/1dd4477df330074d98645ce38fe4cedf05c317d6))
* **tests:** update mock path mkdir lambda to accept arbitrary arguments ([2939796](https://github.com/opencadc/canfar/commit/29397961baf9f0ac4d7640b488dd094349191738))
* **tests:** update URL validation tests to reject 'sftp' scheme ([9117701](https://github.com/opencadc/canfar/commit/9117701bfdf963ce2bf86f4bd0b107b3f026c737))
* **tests:** updates ([53a0a7e](https://github.com/opencadc/canfar/commit/53a0a7e461d1b64d130e968f0e8716c232519b8d))
* **utils:** crypto fix for generating funny names :D ([2eff101](https://github.com/opencadc/canfar/commit/2eff101998c927ce62fed6c414291a4af412e44a))
* **wip:** lint/style/type-hinting ([ced042d](https://github.com/opencadc/canfar/commit/ced042d425d657bbfb1e7375305aebdd304cb855))
* **x509:** fixes for handling unintialized expiry ([76e7523](https://github.com/opencadc/canfar/commit/76e7523344d903c72e4db272d11c1ad526769312))
* **x509:** updated x509 auth utils to be all colocated and updated tests ([9e5e7c6](https://github.com/opencadc/canfar/commit/9e5e7c6553389ac96d8eb018472c189ef60dc4f9))


### Documentation

* **auth:** added auth and context docs ([65d3c2e](https://github.com/opencadc/canfar/commit/65d3c2ef5dcd3150c5aec07f5b801cb530272c9b))
* **bug-reports:** added issue template and docs for reporting bugs ([1e177ea](https://github.com/opencadc/canfar/commit/1e177ea5eee695a103d6b359f38d90626d1166a0))
* **cli:** added docs ([9a7f20a](https://github.com/opencadc/canfar/commit/9a7f20a5b9b48608d246047692bcf3309ed947fd))
* **client:** updates ([3db735b](https://github.com/opencadc/canfar/commit/3db735b8f4b94e9f0dccfc6717c68e6ebf6fdee1))
* **contributing:** add note on alternative tooling for dependency management ([f7683db](https://github.com/opencadc/canfar/commit/f7683db3d5886bdee25bf33aade192ae797f63c5))
* **helpers:** updated docs for distributed.chunk and distributed.stripe usage ([a8c15a0](https://github.com/opencadc/canfar/commit/a8c15a087cbc601bdebbceb311d0216a1976cb06))
* **helpers:** updated docs to be better for advanced examples ([4eb7558](https://github.com/opencadc/canfar/commit/4eb7558f297b57a1d1ba2e2dee62432e3acd2ef6))
* **skaha:** update ([e40bad4](https://github.com/opencadc/canfar/commit/e40bad403b82e743acaf35b53d5180139241b47c))
* **tests:** updated info about slow tests ([a4401a3](https://github.com/opencadc/canfar/commit/a4401a3ef7680f5b23ddc9bc7a0a8ce6dda156e2))
* **updates:** all over, work-in-progress ([8ea1cce](https://github.com/opencadc/canfar/commit/8ea1cced8474ed2be7f6ea92552f306a7cc4a18f))

## [0.7.0](https://github.com/opencadc/canfar/compare/v0.6.1...v0.7.0) (2025-05-28)


### Features

* **session:** added session.events to show deployment events on the cluster, e.g. loading container image etc ([58e9bca](https://github.com/opencadc/canfar/commit/58e9bca90652ffcbcca8eeaecf351123254d62c0))


### Bug Fixes

* **security:** improvements to assertion checks ([2ea1108](https://github.com/opencadc/canfar/commit/2ea11088d2879918d653dd1c7bd8eaf2ceff24d6))
* **security:** X509 certs are checked if valid before first conn. to server ([08327a9](https://github.com/opencadc/canfar/commit/08327a9ea233ed67084f5a1fd6347f919111aea5))
* **session:** events now returns None, when verbose=True ([1b01dd6](https://github.com/opencadc/canfar/commit/1b01dd6cfb5972d6476a297679f341e6b00e1bd2))
* **session:** improved docs, better testing logic to await async sleep ([e54b9af](https://github.com/opencadc/canfar/commit/e54b9af2e011692250e11efb1abf0be6ce53e40b))


### Documentation

* **events:** added session.events docs ([7540062](https://github.com/opencadc/canfar/commit/7540062a53f480555c8e38253a34d2dd6c8484db))
* **session:** docstring ([7189052](https://github.com/opencadc/canfar/commit/7189052f0727ed5937072bb56d6942bf54583fd3))

## [0.6.1](https://github.com/opencadc/canfar/compare/v0.6.0...v0.6.1) (2025-05-22)


### Bug Fixes

* **cleanup:** comments ([8a1a078](https://github.com/opencadc/canfar/commit/8a1a0785232c404b5b0b68cbd4b8b0349d09a34c))
* **gha:** fix for gh-pages push ([27aa8f8](https://github.com/opencadc/canfar/commit/27aa8f816575d41b060aec947b8824ee5322f25b))
* Implement httpx error logging hooks and client integration ([fee71c2](https://github.com/opencadc/canfar/commit/fee71c287a7970cfad1f3db3cd1f12766f716fe1))
* **pre-commit:** cleanup ([abb0839](https://github.com/opencadc/canfar/commit/abb083980a90018d244ce0e4a91ecc363597f2e4))
* **security:** restricting ssl context to use TLSv1.2 at a minimum ([09654d0](https://github.com/opencadc/canfar/commit/09654d01d4fbd3092930fa82ef87d504ca4583c0))

## [0.6.0](https://github.com/opencadc/canfar/compare/v0.5.2...v0.6.0) (2025-05-12)


### Features

* **client:** added loglevel to configure the python logging levels ([431f46d](https://github.com/opencadc/canfar/commit/431f46dd4abebff53edb1485a5d5064ef432f3bf))
* **client:** added token support to skaha client ([6c7c748](https://github.com/opencadc/canfar/commit/6c7c7486b6a078a77b5a6b42e2c8162d95ff80f7))
* **client:** updated skaha client to use httpx instead of requests ([4c10de8](https://github.com/opencadc/canfar/commit/4c10de87451e9687fe29c17f363e5736b36e8203))
* **logs:** added stdout for printing logs in terminal ([0c34cad](https://github.com/opencadc/canfar/commit/0c34cada7fee945d710727222b27e17e7d46bd06))
* **sessions:** added skaha AsyncSession ([2693272](https://github.com/opencadc/canfar/commit/26932724e4533bf1823cfad97e3b9ccc8ef5fd7b))
* **sessions:** added support for firefly ([87d16c1](https://github.com/opencadc/canfar/commit/87d16c1637d5848fbc522c3340c611df40f6d2fa))


### Bug Fixes

* **api:** updated context, images, overview with httpx ([391e857](https://github.com/opencadc/canfar/commit/391e85732dc324b1d2dee51c4d46d558e5d7d72f))
* **client:** changed to the default and max values of parallel conns ([ce552bf](https://github.com/opencadc/canfar/commit/ce552bff74602c3525154a5ef4308d9291e9cc53))
* **client:** deprecated client.verify since it no longer affects any logic ([9eed6e9](https://github.com/opencadc/canfar/commit/9eed6e95db5eadc45ed084bde5eab1cdab7ca727))
* **client:** fixed annotation issues for client, asyncClient ([889a6a8](https://github.com/opencadc/canfar/commit/889a6a8f9072cf663c10d648248e0a2928ba8873))
* **models:** models no longer search for SKAHA_REGISTRY_[USERNAME|SECRET] from environ, this will be supported in future releases with a comprehensive environment variable support accross all configurable variables ([a1702c9](https://github.com/opencadc/canfar/commit/a1702c90c1b735ab329b7eedbdabc5811a0eb915))
* **models:** updated checks for session kind ([a8317f4](https://github.com/opencadc/canfar/commit/a8317f41fa7f59b50d9fb0f7b52bb0a1aafc117d))
* **session:** fixed sync log output when verbose is True ([6ac63f9](https://github.com/opencadc/canfar/commit/6ac63f9e1a13d7c31d3e0626ae638bb40ed27650))
* **session:** solidified the skaha async session api, moved common query building logic to utils.build ([3f11aee](https://github.com/opencadc/canfar/commit/3f11aeea5b8ea3617a7d6eed4b4d86863ce4f856))


### Documentation

* **asyncSession:** added docs ([a8be7fc](https://github.com/opencadc/canfar/commit/a8be7fc540c35f85d24b16f233ef46107302ac5a))
* **client:** updated class docstring ([5531c6f](https://github.com/opencadc/canfar/commit/5531c6f3794312a1fac64ffbed2f4e20033803c2))
* **index:** typo fixes ([bc637c5](https://github.com/opencadc/canfar/commit/bc637c5b0e8e05b17d768e8a7cb7b9fb9dd766ab))
* **index:** updates ([a3c2e2e](https://github.com/opencadc/canfar/commit/a3c2e2e12a9d6311f0a7541c2293749df52138bc))
* **session:** updated docs for session and async sessions ([7e49fef](https://github.com/opencadc/canfar/commit/7e49fef963dd536b2592b73b9c8d091cf0668984))
* **updates:** docs ([c61fecd](https://github.com/opencadc/canfar/commit/c61fecd574dc0db2e7a8b36120b5539416b6bdbe))
* **updates:** site config + token support ([54d6ed9](https://github.com/opencadc/canfar/commit/54d6ed92285a44421450e1139d5f22e62c863694))

## [0.5.2](https://github.com/opencadc/canfar/compare/v0.5.1...v0.5.2) (2025-03-03)


### Bug Fixes

* **session:** fixed kind translation for session.create, increased max replicas limit to 512 ([9bfe357](https://github.com/opencadc/canfar/commit/9bfe3575fb78209df546886d08654874799c7b07))

## [0.5.1](https://github.com/opencadc/canfar/compare/v0.5.0...v0.5.1) (2025-02-26)


### Bug Fixes

* **models:** createSpec model now outputs kind with alias type ([3184d5c](https://github.com/opencadc/canfar/commit/3184d5c8df740d04b652fa94282682de9084b8d3))

## [0.5.0](https://github.com/opencadc/canfar/compare/v0.4.4...v0.5.0) (2024-11-22)


### Features

* **context:** updates to context.resources api ([4d08876](https://github.com/opencadc/canfar/commit/4d08876de0b49201ddef0b8c9ddc01f022fcf11f))


### Bug Fixes

* **docker:** fix for docker build due to uv path install changes ([00fd5de](https://github.com/opencadc/canfar/commit/00fd5de260793d00b33d65216058c94854e73133))


### Documentation

* **style:** updates ([e886d77](https://github.com/opencadc/canfar/commit/e886d77253d9b52f43bd5ab3d4c826b1d8a591c3))

## [0.4.4](https://github.com/opencadc/canfar/compare/v0.4.3...v0.4.4) (2024-11-22)


### Bug Fixes

* **session:** fixed set env in session.create ([00b67ac](https://github.com/opencadc/canfar/commit/00b67ac1c834439596e481e0a5db17c33f9d7290))

## [0.4.3](https://github.com/opencadc/canfar/compare/v0.4.2...v0.4.3) (2024-11-08)


### Bug Fixes

* **models:** create.spec model used in session.create now expects env to be None by default ([c34b110](https://github.com/opencadc/canfar/commit/c34b110fba0e8a84d5e811bc55060fb7a370f6b5))

## [0.4.2](https://github.com/opencadc/canfar/compare/v0.4.0...v0.4.2) (2024-10-30)


### Bug Fixes

* **models:** added logging ([514fda2](https://github.com/opencadc/canfar/commit/514fda226a5167ed200b63f0e0bfab06901f4683))


### Documentation

* **index:** updated the landing page ([e7dbac2](https://github.com/opencadc/canfar/commit/e7dbac2049e4bc9e24886c83d1d971c04119c0a8))

## [0.4.0](https://github.com/opencadc/canfar/commit/b68cefc0f9abf356fea1fdeb42034ba75b4bf42e) (2024-10-25)


### Features

* **build:** added edge container build and attestation ([d07e008](https://github.com/opencadc/canfar/commit/d07e008dd8c4de36a8e20ca50f5a91dc03f8afd4))
* **codecov:** added badge ([373412d](https://github.com/opencadc/canfar/commit/373412d8f8b6a806b111a5d8dac89c64a876d6b3))
* **conduct:** added a code of conduct for skaha community ([f37046e](https://github.com/opencadc/canfar/commit/f37046e4baab6fe83eb00a64e004772d89b8bea2))
* **contributions:** added a guideline ([271a6df](https://github.com/opencadc/canfar/commit/271a6df3a4d3417991488a3571181941be7ae9ce))
* **dockerfile:** added base dockerfile for the project ([28f7e51](https://github.com/opencadc/canfar/commit/28f7e5120d500081c44083f1141eeeacf89e1305))
* **docs:** added conduct,contributing,license and security sections to docs ([5cac3c0](https://github.com/opencadc/canfar/commit/5cac3c0d385564afd27b6d74dd139dd1162a8ae7))
* **github-actions:** added pypi release action and updated client payload ([b0b3593](https://github.com/opencadc/canfar/commit/b0b3593d7166559032de099cf829a96203126f78))
* **license:** project now uses the AGPLv3 license ([706f6f8](https://github.com/opencadc/canfar/commit/706f6f8afa0b649a316a7f77de08571fe22b0e8a))
* **module:** added support for private container registries ([3b47c5c](https://github.com/opencadc/canfar/commit/3b47c5cee4fb5838efb87b9d17a9f7cd6da3d629))
* **packaging:** moved skaha from poetry backend to uv ([3b7b89f](https://github.com/opencadc/canfar/commit/3b7b89fb508d261ea83df269349142be44089abd))
* **security:** added a security policy for the project ([1338e7f](https://github.com/opencadc/canfar/commit/1338e7fecb1855192c414a2ba80c02775a75b86b))
* **security:** ossf scorecard ([719cdfc](https://github.com/opencadc/canfar/commit/719cdfccb68f96eea509ae749cb9dd6fc7c0ba9e))
* **session:** added new feature to delete sessions with name prefix, kind and status ([056254b](https://github.com/opencadc/canfar/commit/056254b9143daa2721486b801093598f1dbc7baa)), closes [#37](https://github.com/opencadc/canfar/issues/37)
* **templates:** added bug report and feature requests templates ([8a8dd20](https://github.com/opencadc/canfar/commit/8a8dd205bebda814902f66cc39924b7280d817dc))
* **client:** updated client to include skaha version in prep for v1 release ([e6360c0](https://github.com/opencadc/canfar/commit/e6360c07d9b305463e00f2f8293e6c9a2dc83f42))
* **overview:** added new overview module ([4a6336f](https://github.com/opencadc/canfar/commit/4a6336ff9d1ff3e05701848a500d35585cb0b154))
* **docs:** added build ([9049b92](https://github.com/opencadc/canfar/commit/9049b92b211bf4081b07f397a1c62ce058f3183b))
* **session:** create session now embeds two env variables into the container, REPLICA_COUNT and REPLICA_ID ([ecbf48a](https://github.com/opencadc/canfar/commit/ecbf48ad19536945f2359e75d0c3482a2e77feee))
* **session:** added support for multiple session management ([219b74c](https://github.com/opencadc/canfar/commit/219b74cefc99264aca8f041a625dea30325c1f0d))
* **session:** skaha.sessions api deprecated ([e184663](https://github.com/opencadc/canfar/commit/e18466330e67a1b714da86062c79710fd459fa39))
* **release-please:** implemented ([2ac9728](https://github.com/opencadc/canfar/commit/2ac972870d84876a74c7631f8af5cad453fab81e))

### Bug Fixes

* **attestation:** added attestation for dockerhub container image ([0ff4ba2](https://github.com/opencadc/canfar/commit/0ff4ba2b321d61483325018d42f39c97d22eb3cb))
* **badge:** update to codeql bagde url ([c95b6e0](https://github.com/opencadc/canfar/commit/c95b6e075c8c81f079bca7936940da01645f04a7))
* **ci/cd:** bugfixes ([b4b153c](https://github.com/opencadc/canfar/commit/b4b153c5dbd92d127fb2ce6a6ac17bdf697b5cb7))
* **ci/cd:** fix for docs build ([98eea9b](https://github.com/opencadc/canfar/commit/98eea9b1c7a363fbfea4fef42a572af73df7f63d))
* **ci/cd:** fixes for action deprecations, and uv errors ([6a5af8c](https://github.com/opencadc/canfar/commit/6a5af8c5174f89f23ccd5ae490f0850761275f6f))
* **CI:** change to pre-commit checks ([6216b02](https://github.com/opencadc/canfar/commit/6216b0279b14e7d716e01f7f9782405ecb9244ca))
* **ci:** ci indent fix ([4e02f72](https://github.com/opencadc/canfar/commit/4e02f7258a51493fcaef6cf52817ce6799eb8cd7))
* **ci:** fix to edge container build ([59924bd](https://github.com/opencadc/canfar/commit/59924bd8193f609ec2e958eea59a333469d41de3))
* **ci:** improved secret cleanup ([990c5a1](https://github.com/opencadc/canfar/commit/990c5a1e461843db681417bb229bcb51c13d8aed))
* **contribution:** updated guidelines ([bc5400e](https://github.com/opencadc/canfar/commit/bc5400e9b2901d76a53c502d10688bf7f9361dfa))
* **dockerfile:** fix to stage names ([f46b081](https://github.com/opencadc/canfar/commit/f46b081dc6d9e7013e23f99e5e4e41e755dac81a))
* **docs/ci:** small fixes ([e92c9eb](https://github.com/opencadc/canfar/commit/e92c9eb004d3517a3f639b5c84fbc8eb8e7fa27c))
* **docs:** updated doc/status/badge links ([6efed00](https://github.com/opencadc/canfar/commit/6efed008e292c557cbf44f7f1c3ca2113f3d14af))
* **github-actions:** added fixes for release deployments ([dc1b03d](https://github.com/opencadc/canfar/commit/dc1b03d5151f9b839eceb0ff616004efc729fa38))
* **github-actions:** possible fix for deployment action ([41e1886](https://github.com/opencadc/canfar/commit/41e1886e200a93f23b251259cf7b25192baa5445))
* **github-actions:** release actions now checkout tag_name ref for code ([ebffafe](https://github.com/opencadc/canfar/commit/ebffafe6d11149d8fc05b9a4787dce16923f9c76))
* **readme:** codeql bagde url ([197a6eb](https://github.com/opencadc/canfar/commit/197a6eb2ccbcb1451d5ce0fd15672e80dd9d87d6))
* **tests:** debugging ci/cd and common errors ([7d6b3a9](https://github.com/opencadc/canfar/commit/7d6b3a979d0436acb4a9914d988f03e6a797b552))
* **tests:** fixed issue with session tests ([d004fde](https://github.com/opencadc/canfar/commit/d004fde6b9cf17cf49bac833151d2fc5945486d6))
* **tests:** fixed issues with codecov tokens ([07f87d9](https://github.com/opencadc/canfar/commit/07f87d984959501329dcca1e6ee7ed83f14c3f1a))
* **tests:** fixed session tests to be more consistent and run ~60s ([19f0a6e](https://github.com/opencadc/canfar/commit/19f0a6e00414bdd883ae699de1fb4edac5f5fba7))
* **tests:** fixed threading issue caused when one of the futures timesout ([ba55a38](https://github.com/opencadc/canfar/commit/ba55a380ab5f8bd9c06e34a9c6cf543ea4ec7923))
* **tests:** fixes for session tests ([b3f3e48](https://github.com/opencadc/canfar/commit/b3f3e4813953bc31e58c864f1f36f70a53bdac41))
* **typing:** multiple type hint fixes throughout the project ([a533481](https://github.com/opencadc/canfar/commit/a53348166f8573af8c9780ded4a08f0fe95d6e44))
* **utils:** fixed logging x2 issue ([7e218df](https://github.com/opencadc/canfar/commit/7e218df82d7b97087a84ad8ea0ee621a029363e3))
* **docs:** updated docs to include changelog, added reference for calling gpus in session.create ([e58f9be](https://github.com/opencadc/canfar/commit/e58f9be5ae07264bd8046d1980a742c4124d34a1))
* **deps:** updates ([5644e15](https://github.com/opencadc/canfar/commit/5644e15c5b28de2a54be2607d87ca2a3439e7659))
* **session:** fix for spawning sessions with gpus ([961f766](https://github.com/opencadc/canfar/commit/961f76673783f948a6cf0c3c2b70bb34e4d6d853))
* **tests:** fixed session tests, which now default spawn with name-{replica-id} format ([7e48031](https://github.com/opencadc/canfar/commit/7e48031281e5ed1e35b891655769977aa4d3fc44))
* **env:** fixed multiple tests and added support for multiple env parameters ([c0500bf](https://github.com/opencadc/canfar/commit/c0500bf9c49a359f0b45205a5d1d6524144940f1))
* **client:** updated session header to have the correct content-type ([3146e41](https://github.com/opencadc/canfar/commit/3146e418b6e075edcd5e34dd03e5b94879b17c08))
* **images:** images api now always prunes ([a436e21](https://github.com/opencadc/canfar/commit/a436e21085f00e5f6e5a408b1ff0bc486c6881f4))
* **pre-commit:** fixed broken pre-commit config ([baedb82](https://github.com/opencadc/canfar/commit/baedb825a63efca35573d064836b0928e2579029))
* **type-hints:** fixed broken hints ([9f4e9db](https://github.com/opencadc/canfar/commit/9f4e9dbba8a923d19e5e180f291c7ff216db9c64))
* **type-hints:** fixed broken type hints ([c1d1356](https://github.com/opencadc/canfar/commit/c1d1356bbba6642bb86e12b1aaf553094e83ea04))
* **gha:** fix to release action ([cc7b61a](https://github.com/opencadc/canfar/commit/cc7b61a472da50463f3159aac46f6aa3ae49e79c))

### Documentation

* **github-actions:** changed the workflow name ([868e114](https://github.com/opencadc/canfar/commit/868e1147e7a32c69d92cc325db7b3074feeace31))
* **README:** updated with CI status ([175ffce](https://github.com/opencadc/canfar/commit/175ffcecdeb6e89f45c078180b732f22890b6403))
* **sessions:** added docs for destroy_with fucntionality ([afd0a11](https://github.com/opencadc/canfar/commit/afd0a1115dfd10535aa9cee9decda22136f6f10f))
* **skaha:** updated all docs ([04551c9](https://github.com/opencadc/canfar/commit/04551c925320cc7bc068f554705975f2c429f4a5))
* **docs:** updates with a new ability to edit docs via PR ([aa2314d](https://github.com/opencadc/canfar/commit/aa2314d9f57778e7328f1c9f2fd64470a76af66b))
* **readme:** update ([1b975b6](https://github.com/opencadc/canfar/commit/1b975b67da82a68d8c5072cc5739dcd024f39584))
* **docs:** build command issue ([becbc60](https://github.com/opencadc/canfar/commit/becbc60fb605dd832a90b6b5e5941ce07dc092b6))
* **docs:** fixed build issue ([98b0543](https://github.com/opencadc/canfar/commit/98b0543f933087cac63955c40dd424285f70656f))
* **docs:** created documentation for the project ([e0f5483](https://github.com/opencadc/canfar/commit/e0f5483c2c72cd489258a84e3cb06d142a06f4da))
* **API:** changed where order of docs ([569d34f](https://github.com/opencadc/canfar/commit/569d34f00747fd1d2eff8f997ae277b63080df50))
