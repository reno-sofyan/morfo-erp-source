# Components Lock

Versi persis setiap komponen pihak ketiga yang berjalan di lingkungan dev. Dibuat otomatis oleh
`scripts/update_components_lock.py`; jangan diedit manual. Lisensi dibaca dari file LICENSE
masing-masing repo. Dipakai untuk penawaran source code (GPLv3 Pasal 6, AGPLv3 Pasal 13).

_Diperbarui: 2026-11-27_

| App | Repo | Ref | Commit | Lisensi | File lisensi |
|---|---|---|---|---|---|
| frappe | https://github.com/frappe/frappe | `v16.61.0` | `8b19f8c8e334b48e14ecee7231a1a98774c2ebd5` | MIT | `LICENSE` |
| erpnext | https://github.com/frappe/erpnext | `v16.61.0` | `d770a3a62e21113b61c0c9fb932ad5ee236b74ef` | GPL-3.0 | `license.txt` |
| crm | https://github.com/frappe/crm | `v16.5.0` | `5c94d58af7a769bcb05fcb5ca72899ecd76592f9` | AGPL-3.0 | `LICENSE` |

## Komponen AGPL

Komponen di bawah berlisensi AGPL. Jika dimodifikasi, source code versi modifikasi yang sedang
berjalan **wajib ditawarkan** ke setiap pengguna yang memakainya lewat jaringan (AGPLv3 Pasal 13),
walaupun hanya SaaS. Ubah lewat custom app atau override, dan catat setiap modifikasi.

- `crm` (AGPL-3.0), commit `5c94d58af7a769bcb05fcb5ca72899ecd76592f9`

## Image dan layanan

| Komponen | Versi |
|---|---|
| Image bench | `docker.io/frappe/bench@sha256:19654704d2c68545fd541ff251c83a9017edea5e15885fa63b7d893156188c3f` |
| MariaDB | `docker.io/library/mariadb@sha256:e1d5495f445654134f226f55a41ce0da227116f6f27f283101f405c794d841fc` |
| Redis | `docker.io/library/redis@sha256:7f7d30b7fdd09467bac58198a1f166dd69789d348d4fe859cccb20e0cf287fbe` |
