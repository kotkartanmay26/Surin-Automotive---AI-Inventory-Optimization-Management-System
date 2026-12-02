import React, { useEffect, useRef } from 'react';
import { Animated, Text, View } from 'react-native';
import { Card, Page, BodyText, Label, colors } from '../src/ui';

export default function Practical11({ onBack }) {
  const opacity = useRef(new Animated.Value(0)).current;
  useEffect(() => { Animated.timing(opacity, { toValue: 1, duration: 1000, useNativeDriver: true }).start(); }, [opacity]);
  return <Page number={11} title="Fade-in Animation" onBack={onBack}>
    <Card><Label>ANIMATED API</Label><BodyText>The content fades in when this screen mounts.</BodyText>
      <View style={{ minHeight: 260, alignItems: 'center', justifyContent: 'center', backgroundColor: '#F4F7FC', borderRadius: 16 }}>
        <Animated.View style={{ opacity, alignItems: 'center', gap: 10, transform: [{ translateY: opacity.interpolate({ inputRange: [0,1], outputRange: [18,0] }) }] }}>
          <View style={{ width: 92, height: 92, borderRadius: 30, backgroundColor: colors.blue, alignItems: 'center', justifyContent: 'center' }}><Text style={{ fontSize: 42 }}>✨</Text></View>
          <Text style={{ color: colors.ink, fontSize: 18, fontWeight: '900' }}>Welcome, Aarav!</Text>
          <Text style={{ color: colors.muted, fontSize: 12 }}>Your new screen is ready.</Text>
        </Animated.View>
      </View>
    </Card>
  </Page>;
}

