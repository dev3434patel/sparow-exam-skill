---
name: exam-form
description: >-
  Checks photo and signature files against the size, pixel and format limits of an Indian exam form before upload, and lists the documents to keep ready. Use for "photo size for SSC form", "signature not uploading", "resize photo to 20 KB".
---

# exam-form

Most rejected uploads fail on a number that can be checked first. Take the limits from the notice.

```bash
python3 "<skill-folder>/scripts/formcheck.py" photo.jpg --kb 20-50 --shape 3.5x4.5 --format JPEG
python3 "<skill-folder>/scripts/formcheck.py" signature.jpg --kb 10-20 --px 140x60
```

The tool reads the real file, so a PNG renamed to `.jpg`, a file that was cut off and a phone photo stored sideways are caught. It works on the user's machine and uploads nothing.

When a line says FIX, offer to resize a copy. Keep the original. If a small signature stays under the lowest KB, crop close to the ink first, then save it at top JPEG quality and in colour. If it still falls short, say so. A blank or wrong picture is not worth resizing: ask for the right one. Only crop, resize and compress: do not change the face, background or age of the photo, and do not create a signature.

The tool cannot judge blur, glasses, a cap or an old photo. Read those rules from the notice aloud to the user.

Then make a document list from the notice. Remind the user to match the name and birth date on the class 10 certificate. The user fills and submits the form.

`<skill-folder>` is the folder that holds this file. Python 3.8 or newer runs the script, nothing to install. If you cannot run code here, do the same steps by hand and say that the script was not used.
