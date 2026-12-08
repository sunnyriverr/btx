# atlas: report an early daemon launch failure

Stock spawn-only logic reported success for an occupied datadir. The candidate used the production startup observer and reported exit 1. The same isolated daemon stayed responsive in both healthy control runs, and a clean early parent exit remained a success with readiness unobserved. The probe used the verified older Mac daemon and did not launch the Atlas WebView.

Base: `9bd47ea80070612eda68f838e0b680f0ac579592`. Candidate: `8b431889ba0ae867740e622e7a82aee1d866bf68`.

[stock-launch-final.log](stock-launch-final.log) · [candidate-launch-final.log](candidate-launch-final.log) · [native-check.log](native-check.log)

Limits: Native file picker, confirmation and UI toast, actual backgrounding by a daemonizing parent, Windows/Linux application paths and a signed installer.
