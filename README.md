# ONNX Runtime Apple Artifacts

This repository distributes a Swift Package Manager binary dependency for [MaiaEmbedded](https://github.com/Trickfest/MaiaEmbedded). It repackages native ONNX Runtime libraries from Microsoft's official NuGet package into an Apple XCFramework ZIP. MaiaEmbedded consumes the ZIP with a versioned URL and a SHA-256 checksum in `Package.swift`.

## ONNX Runtime 1.24.2

- [Download the XCFramework ZIP](https://github.com/Trickfest/ONNXRuntimeAppleArtifacts/releases/download/v1.24.2/onnxruntime-1.24.2-nuget-apple.zip)
- SHA-256 `99d4d32b79e4c951a45e322e3c4c5eb08171d9b0199b68dd5c0d4c11a9e32c1d` (39,897,353 bytes)
- Slices for iOS arm64 devices, iOS arm64 and x86_64 simulators, and macOS arm64

The upstream input is [Microsoft.ML.OnnxRuntime 1.24.2](https://www.nuget.org/packages/Microsoft.ML.OnnxRuntime/1.24.2), 124,756,536 bytes with SHA-256 `782564d3d68e87269ea1812cc94710ad06fe014faf093f01a6f89d0bd58719d3`. The iOS library bytes come from the XCFramework inside that package. The macOS library is placed in a versioned framework with a framework-relative install name and an ad hoc signature. The ZIP includes the original Microsoft MIT license and third-party notices, plus a receipt with the input hash and packaged file hashes. The NuGet metadata names [the archived upstream source revision](https://archive.softwareheritage.org/browse/revision/058787ceead760166e3c50a0a4cba8a833a6f53f/).

## Reproduce the archive

Run these commands in a fresh parent directory on an Apple silicon Mac with Xcode and Python 3.9 or later. The release used Xcode 27.1 (27A9275), Python 3.9.6, and zlib 1.2.12.

```sh
git clone --branch v1.24.2 https://github.com/Trickfest/ONNXRuntimeAppleArtifacts.git
git clone --branch v2.0.0 https://github.com/Trickfest/MaiaEmbedded.git
cd ONNXRuntimeAppleArtifacts

test "$(git -C ../MaiaEmbedded rev-parse HEAD)" = feb2f2fb25265d655d74e9af427bb5e48da74966
python3 ../MaiaEmbedded/Scripts/provision-onnx-runtime.py \
  --output "$PWD/.build/onnxruntime.xcframework"
python3 package-xcframework.py .build/onnxruntime.xcframework \
  .build/onnxruntime-1.24.2-nuget-apple.zip
swift package compute-checksum .build/onnxruntime-1.24.2-nuget-apple.zip
```

The provisioner verifies the NuGet input before assembly, and the ZIP script uses fixed timestamps, sorted entries and Unix symlink metadata. Compare the resulting checksum with the release checksum. Apple code-signing and ZIP compression implementations can vary by toolchain version.

## Licensing

The packaging script is covered by [this repository's MIT license](LICENSE). ONNX Runtime retains Microsoft's MIT license and third-party notices inside the archive. The linked MaiaEmbedded provisioner retains its AGPL-3.0-only license. This is independent packaging of Microsoft's public release.
