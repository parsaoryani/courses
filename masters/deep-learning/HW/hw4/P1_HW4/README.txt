
Dear TA,

I have attached my final submission for Homework 4 (P1_VAE). To ensure submission integrity, I have included a digital Timestamp (RFC 3161).

Submission Links:

Sharif Portal: https://my.sharif.edu/s/4NiF4gXcMacHd34

Backup/Drive: https://drive.google.com/file/d/1mUTmpO4WXho4GYI3fOklREBY854rEWBy/view

Files Included:

Notebook: P1_VAE_ParsaOryani_404208491.ipynb

Timestamp Token: response.tsr

Verification Instructions:

The response.tsr file provides immutable proof of the finalization time.

To check the timestamp (GenTime):

openssl ts -reply -in response.tsr -text

To verify file integrity:

openssl ts -verify -data "P1_VAE_ParsaOryani_404208491.ipynb" -in response.tsr -CAfile <path_to_digicert_ca_cert>

Best regards,

Parsa Oryani
