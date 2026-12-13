# Guide Helpline Demo

A phone-style web demo where trekking guides in Nepal ask about weather, landslides and floods in Nepali.

**Demo only. All information is made-up sample data. Do not use it for safety decisions.**

## Run

1. Install Python 3.
2. Run `python model.py` (on Windows, `py model.py` also works).
3. Open http://localhost:8000 in Chrome.
4. Press **Call**, then type or speak a question.

## Try these

- आज मौसम कस्तो छ?
- बाटोमा पहिरो गएको छ?
- मलाई आपत पर्‍यो, मद्दत चाहियो।

## Limits

- Replies are chosen by keywords. No AI model is connected yet.
- It does not make or receive real phone calls.
- Voice input needs a supported browser, microphone permission and internet.
- Spoken Nepali replies need a Nepali voice on the device. The text reply always shows.

## Next steps

Connect an AI model, official warning data and a real phone service.
