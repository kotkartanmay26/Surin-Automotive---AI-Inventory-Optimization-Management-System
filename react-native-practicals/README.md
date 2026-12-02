# RN Practical Lab

An Expo React Native app with 18 separate, labeled practical screens. The numbered menu opens each screen; for browser screenshots or direct review, open `http://localhost:8081/?p=1` through `?p=18`.

## Run on web

```powershell
npm install
npx expo start --web
```

## Run in Expo Go

```powershell
npm install
npx expo start
```

Scan the terminal QR code from Expo Go on an Android or iOS phone. Camera permission and capture are implemented with `expo-camera`; camera hardware is not emulated in web screenshots. Practical 18 also offers the native photo library as a real device fallback.

The REST API practicals use JSONPlaceholder. They display loading and request error states if the public service or network is unavailable. AsyncStorage practicals share a local student profile key so Practical 16 can retrieve what Practical 15 saved.

Screenshots are generated from the running Expo web app and stored in `../Practical_Outputs/`. The combined PDF is stored in `../output/pdf/`.
