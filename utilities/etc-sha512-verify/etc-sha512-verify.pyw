# Copyright © 2026 Edward Teach Computing. All rights reserved.
# SPDX-License-Identifier: GPL-3.0-only
# Licensed under GNU GPL version 3 only; see LICENSE.
# Modified 2026-12-10: reorganized from standalone v0.1.4.

"""Launch ETC SHA-512 Verify on Windows."""

import sys

if __name__ == "__main__":
    if sys.argv[1:]:
        from etc_sha512_verify.cli import main

        if sys.stdout is not None and not sys.stdout.isatty():
            sys.stdout.reconfigure(encoding="utf-8")
        raise SystemExit(main(sys.argv[1:]))

    from etc_sha512_verify.application import main

    main()
