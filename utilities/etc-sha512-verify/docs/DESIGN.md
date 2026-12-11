# Design

Launcher calls application.main. Tk owns UI and polls a queue; one executor performs checksum work. checksum groups selections by manifest, invokes windows_lock, reads manifest, hashes and stages new rows. manifest handles GNU syntax and replacement. windows_drop handles native callbacks. identity and version hold metadata. No runtime identity JSON is necessary. Native mutex serializes cooperating processes within its Windows session; external writers can race.
