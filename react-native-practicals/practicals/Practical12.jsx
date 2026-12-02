import React, { useRef, useState } from 'react';
import { Animated, Text, View } from 'react-native';
import { Card, Page, PrimaryButton, BodyText, Label, colors } from '../src/ui';

export default function Practical12({ onBack }) {
  const scale = useRef(new Animated.Value(1)).current;
  const [runs, setRuns] = useState(0);
  const replay = () => {
    scale.setValue(0.72);
    Animated.spring(scale, { toValue: 1, friction: 4, tension: 90, useNativeDriver: true }).start();
    setRuns(value => value + 1);
  };
  return <Page number={12} title="Replayable Button Animation" onBack={onBack}>
    <Card><Label>ANIMATE ON DEMAND</Label><BodyText>Tap the button to replay a spring scale animation.</BodyText>
      <View style={{ minHeight: 255, alignItems: 'center', justifyContent: 'center', backgroundColor: '#F4F7FC', borderRadius: 16 }}>
        <Animated.View style={{ transform: [{ scale }] }}><View style={{ width: 112, height: 112, borderRadius: 38, backgroundColor: colors.blue, alignItems: 'center', justifyContent: 'center' }}><Text style={{ fontSize: 49 }}>🎉</Text></View></Animated.View>
        <Text style={{ color: colors.muted, fontSize: 12, marginTop: 17 }}>Animation played {runs} {runs === 1 ? 'time' : 'times'}</Text>
      </View>
      <PrimaryButton title="▶  Replay animation" onPress={replay} />
    </Card>
  </Page>;
}

