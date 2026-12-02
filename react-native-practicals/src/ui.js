import React from 'react';
import { Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';

export const colors = {
  ink: '#14233B', muted: '#65748B', blue: '#2857D5', lightBlue: '#EAF0FF',
  bg: '#F4F7FC', card: '#FFFFFF', line: '#E2E8F2', green: '#137A55', red: '#B93838',
};

export function Page({ number, title, children, onBack, scroll = true }) {
  const content = (
      <View style={[styles.pageBody, !scroll && { flex: 1 }]}>
      <View style={styles.pageHeading}>
        <View style={styles.numberPill}><Text style={styles.numberText}>PRACTICAL {String(number).padStart(2, '0')}</Text></View>
        <Text style={styles.title}>{title}</Text>
      </View>
      {children}
    </View>
  );
  return (
    <View style={styles.page}>
      <View style={styles.topbar}>
        <View><Text style={styles.brand}>RN PRACTICAL LAB</Text><Text style={styles.brandSub}>React Native · Expo</Text></View>
        {onBack ? <Pressable onPress={onBack} style={styles.back}><Text style={styles.backText}>‹  All practicals</Text></Pressable> : null}
      </View>
      {scroll ? <ScrollView contentContainerStyle={styles.scroll}>{content}</ScrollView> : <View style={styles.fill}>{content}</View>}
    </View>
  );
}

export function Card({ children, style }) { return <View style={[styles.card, style]}>{children}</View>; }
export function Label({ children, style }) { return <Text style={[styles.label, style]}>{children}</Text>; }
export function BodyText({ children, style }) { return <Text style={[styles.body, style]}>{children}</Text>; }
export function PrimaryButton({ title, onPress, disabled = false }) {
  return <Pressable onPress={onPress} disabled={disabled} style={({ pressed }) => [styles.button, disabled && styles.disabled, pressed && !disabled && styles.pressed]}><Text style={styles.buttonText}>{title}</Text></Pressable>;
}
export function SecondaryButton({ title, onPress }) {
  return <Pressable onPress={onPress} style={({ pressed }) => [styles.secondary, pressed && styles.pressed]}><Text style={styles.secondaryText}>{title}</Text></Pressable>;
}
export function Stat({ label, value }) { return <View style={styles.stat}><Text style={styles.statValue}>{value}</Text><Text style={styles.statLabel}>{label}</Text></View>; }
export function Info({ title, children, tone = 'blue' }) {
  const toneStyle = tone === 'red' ? styles.infoRed : tone === 'green' ? styles.infoGreen : styles.infoBlue;
  return <View style={[styles.info, toneStyle]}><Text style={styles.infoTitle}>{title}</Text><Text style={styles.body}>{children}</Text></View>;
}

export const styles = StyleSheet.create({
  page: { flex: 1, backgroundColor: colors.bg },
  topbar: { minHeight: 70, paddingHorizontal: 20, paddingVertical: 12, flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', backgroundColor: colors.card, borderBottomWidth: 1, borderColor: colors.line },
  brand: { color: colors.ink, fontWeight: '900', letterSpacing: 1.2, fontSize: 13 },
  brandSub: { color: colors.muted, fontSize: 11, marginTop: 3 },
  back: { paddingVertical: 9, paddingHorizontal: 12, borderRadius: 10, backgroundColor: colors.lightBlue },
  backText: { color: colors.blue, fontSize: 13, fontWeight: '700' },
  scroll: { padding: 18, paddingBottom: 40, width: '100%', maxWidth: 620, alignSelf: 'center' },
  fill: { flex: 1, width: '100%', maxWidth: 620, alignSelf: 'center' },
  pageBody: { gap: 14 },
  pageHeading: { gap: 9, marginBottom: 2 },
  numberPill: { alignSelf: 'flex-start', paddingHorizontal: 10, paddingVertical: 5, borderRadius: 99, backgroundColor: colors.lightBlue },
  numberText: { color: colors.blue, fontWeight: '800', fontSize: 10, letterSpacing: 0.7 },
  title: { color: colors.ink, fontSize: 23, fontWeight: '800', lineHeight: 29 },
  card: { backgroundColor: colors.card, borderWidth: 1, borderColor: colors.line, borderRadius: 18, padding: 17, gap: 11, shadowColor: '#24395B', shadowOpacity: 0.04, shadowRadius: 10, shadowOffset: { width: 0, height: 4 }, elevation: 1 },
  label: { color: colors.ink, fontSize: 15, fontWeight: '800' },
  body: { color: colors.muted, fontSize: 13, lineHeight: 20 },
  button: { minHeight: 48, paddingHorizontal: 16, paddingVertical: 13, justifyContent: 'center', alignItems: 'center', backgroundColor: colors.blue, borderRadius: 12 },
  buttonText: { color: 'white', fontSize: 14, fontWeight: '800' },
  secondary: { minHeight: 44, paddingHorizontal: 14, paddingVertical: 11, justifyContent: 'center', alignItems: 'center', backgroundColor: colors.lightBlue, borderRadius: 12 },
  secondaryText: { color: colors.blue, fontSize: 13, fontWeight: '800' },
  disabled: { opacity: 0.5 }, pressed: { opacity: 0.82 },
  stat: { flex: 1, minHeight: 82, backgroundColor: colors.lightBlue, borderRadius: 14, alignItems: 'center', justifyContent: 'center', padding: 10, gap: 3 },
  statValue: { color: colors.blue, fontWeight: '900', fontSize: 22 },
  statLabel: { color: colors.muted, fontSize: 11, fontWeight: '700' },
  info: { borderRadius: 13, padding: 14, gap: 5 }, infoBlue: { backgroundColor: '#EEF3FF' }, infoGreen: { backgroundColor: '#EAF8F1' }, infoRed: { backgroundColor: '#FFF0F0' },
  infoTitle: { color: colors.ink, fontSize: 13, fontWeight: '800' },
});

