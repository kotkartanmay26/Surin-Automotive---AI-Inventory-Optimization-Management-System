import React from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import { Text, View } from 'react-native';
import { Card, Page, PrimaryButton, BodyText, Label, colors } from '../src/ui';

const Stack = createNativeStackNavigator();
function FirstScreen({ navigation }) {
  return <View style={{ flex: 1, backgroundColor: colors.bg, padding: 16, justifyContent: 'center' }}><Card style={{ alignItems: 'flex-start' }}>
    <Text style={{ fontSize: 38 }}>📱</Text><Label>SCREEN ONE</Label><BodyText>This is the first screen in the app.</BodyText>
    <PrimaryButton title="Open course details  →" onPress={() => navigation.navigate('Details')} />
  </Card></View>;
}
function DetailsScreen({ navigation }) {
  return <View style={{ flex: 1, backgroundColor: colors.bg, padding: 16, justifyContent: 'center' }}><Card style={{ alignItems: 'flex-start' }}>
    <Text style={{ fontSize: 38 }}>🧭</Text><Label>SCREEN TWO</Label><BodyText>React Navigation moved to this second screen.</BodyText>
    <PrimaryButton title="Go back to Home" onPress={() => navigation.goBack()} />
  </Card></View>;
}

export default function Practical08({ onBack }) {
  return <Page number={8} title="Two-Screen Navigation" onBack={onBack} scroll={false}>
    <Card><BodyText>Stack navigation with a back action.</BodyText></Card>
    <View style={{ flex: 1, minHeight: 400, overflow: 'hidden', borderRadius: 16 }}>
      <NavigationContainer>
        <Stack.Navigator screenOptions={{ headerStyle: { backgroundColor: 'white' }, headerTintColor: colors.ink, headerTitleStyle: { fontWeight: '800' }, contentStyle: { backgroundColor: colors.bg } }}>
          <Stack.Screen name="Home" component={FirstScreen} options={{ title: 'Course Home' }} />
          <Stack.Screen name="Details" component={DetailsScreen} options={{ title: 'Course Details' }} />
        </Stack.Navigator>
      </NavigationContainer>
    </View>
  </Page>;
}

