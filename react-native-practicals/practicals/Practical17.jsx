import React from 'react';
import { ActivityIndicator, Text, View } from 'react-native';
import { CameraView, useCameraPermissions } from 'expo-camera';
import { Card, Page, PrimaryButton, BodyText, Label, Info, colors } from '../src/ui';

export default function Practical17({ onBack }) {
  const [permission, requestPermission] = useCameraPermissions();
  return <Page number={17} title="Expo Camera Permission" onBack={onBack}>
    <Card><Label>DEVICE CAMERA ACCESS</Label><BodyText>Request permission before opening the camera preview.</BodyText>
      {!permission ? <ActivityIndicator color={colors.blue} /> : null}
      {permission && permission.granted ? <View style={{ height: 255, overflow: 'hidden', borderRadius: 14 }}><CameraView style={{ flex: 1 }} facing="back" /></View> : null}
      {permission && !permission.granted ? <View style={panel}><Text style={{ fontSize: 45 }}>📷</Text><Text style={{ color: colors.ink, fontWeight: '900', fontSize: 15 }}>Camera permission required</Text><BodyText style={{ textAlign: 'center' }}>Allow camera access to see the live preview. Expo Go may ask for permission on your phone.</BodyText></View> : null}
      {permission && !permission.granted ? <PrimaryButton title="Allow camera access" onPress={requestPermission} /> : null}
      {permission?.granted ? <Info title="Permission granted" tone="green">The live camera preview is active.</Info> : null}
      {permission && !permission.granted && permission.canAskAgain === false ? <Info title="Permission blocked" tone="red">Enable Camera in your device settings, then reopen this practical.</Info> : null}
    </Card>
    <Info title="Browser preview note">Camera hardware and permission prompts may not be available in this web preview. The same screen requests permission in Expo Go.</Info>
  </Page>;
}
const panel = { minHeight: 200, alignItems: 'center', justifyContent: 'center', gap: 9, backgroundColor: '#F4F7FC', borderRadius: 14, padding: 20 };

