# Load an image from Zenodo

Use this if Docker Hub is unavailable or you need the archived copy.

```bash
# files downloaded from the Zenodo record of the tag
sha256sum -c SHA256SUMS.txt
gzip -dc REPO_TAG.tar.gz | docker load
docker run --rm firesimulations/REPO:TAG bash /opt/tests/smoke.sh
```

The archive contains the image as `docker save` writes it. Its registry digest is listed in `registry-manifest.json` and in the release note; the image ID inside the archive is listed in `image-manifest.json`.
