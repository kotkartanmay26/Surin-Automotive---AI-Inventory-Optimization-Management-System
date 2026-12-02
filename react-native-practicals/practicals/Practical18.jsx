import React, { useRef, useState } from 'react';
import { ActivityIndicator, Image, Text, View } from 'react-native';
import { CameraView, useCameraPermissions } from 'expo-camera';
import * as ImagePicker from 'expo-image-picker';
import { Card, Page, PrimaryButton, SecondaryButton, BodyText, Label, Info, colors } from '../src/ui';

export default function Practical18({ onBack }) {
  const cameraRef = useRef(null);
  const [permission, requestPermission] = useCameraPermissions();
  const [photo, setPhoto] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const capture = async () => {
    if (!cameraRef.current) return;
    setBusy(true); setError('');
    try { const result = await cameraRef.current.takePictureAsync({ quality: 0.8 }); if (result?.uri) setPhoto(result.uri); }
    catch (err) { setError(err.message || 'Unable to capture image on this device.'); }
    finally { setBusy(false); }
  };
  const choosePhoto = async () => {
    setError('');
    const permissionResult = await ImagePicker.requestMediaLibraryPermissionsAsync();
    if (!permissionResult.granted) { setError('Gallery permission was not granted.'); return; }
    const result = await ImagePicker.launchImageLibraryAsync({ mediaTypes: ['images'], allowsEditing: true, quality: 0.85 });
    if (!result.canceled && result.assets?.[0]?.uri) setPhoto(result.assets[0].uri);
  };
  return <Page number={18} title="Capture and Display Photo" onBack={onBack}>
    <Card><Label>CAMERA CAPTURE</Label><BodyText>Take a photograph and display the captured image below.</BodyText>
      {!permission ? <ActivityIndicator color={colors.blue} /> : null}
      {permission && !permission.granted ? <View style={panel}><Text style={{ fontSize: 44 }}>📸</Text><Text style={{ color: colors.ink, fontSize: 14, fontWeight: '900' }}>Camera access is needed</Text><BodyText style={{ textAlign: 'center' }}>Grant permission to open the live camera. On a phone, launch with Expo Go.</BodyText></View> : null}
      {permission?.granted && !photo ? <View style={{ height: 245, overflow: 'hidden', borderRadius: 14, backgroundColor: '#18243A' }}><CameraView ref={cameraRef} style={{ flex: 1 }} facing="back" /></View> : null}
      {photo ? <View style={{ gap: 8 }}><Image source={{ uri: photo }} resizeMode="cover" style={{ height: 260, width: '100%', borderRadius: 14, backgroundColor: '#E5EAF2' }} /><Text style={{ color: colors.green, fontWeight: '800', fontSize: 12 }}>✓  Image captured / selected on this device</Text><SecondaryButton title="Retake photo" onPress={() => setPhoto(null)} /></View> : null}
      {permission?.granted ? <PrimaryButton title={busy ? 'Capturing…' : '●  Capture photo'} onPress={capture} disabled={busy} /> : null}
      {!photo ? <SecondaryButton title="Choose a photo from gallery" onPress={choosePhoto} /> : null}
      {error ? <Info title="Camera / gallery status" tone="red">{error}</Info> : null}
    </Card>
    <Info title="Hardware verification">A real camera image appears only after the user grants device permission and captures or selects a photo. This browser preview will not invent a captured image.</Info>
  </Page>;
}
const panel = { minHeight: 200, alignItems: 'center', justifyContent: 'center', gap: 8, backgroundColor: '#F4F7FC', borderRadius: 14, padding: 20 };

