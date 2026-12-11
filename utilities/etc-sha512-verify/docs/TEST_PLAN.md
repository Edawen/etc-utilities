# Test plan

Automated tests exercise hashing, manifest parsing, preservation, rejection and verification with mocked platform locking. On Windows, manually test Explorer drops on all controls, manual selection, multiple folders, repeat verification, modified files, Unicode filenames, malformed manifests, concurrent instances, locked files, About dialog and close during active hashing. Test Windows 10 and 11 before publishing. Linux tests cannot validate native Win32 integration.
