import { StyleSheet, Text, View } from "react-native";

import { useTheme } from "../theme/ThemeContext";

export type LegalSection = { title: string; paragraphs: string[] };

type Props = {
  updatedAt: string;
  intro: string;
  sections: LegalSection[];
};

/** Gizlilik politikasi ve kullanim sartlari gibi metin sayfalarinin ortak gorunumu. */
export function LegalDocument({ updatedAt, intro, sections }: Props) {
  const { colors } = useTheme();

  return (
    <View>
      <Text style={[styles.updated, { color: colors.textSecondary }]}>Son güncelleme: {updatedAt}</Text>
      <Text style={[styles.paragraph, { color: colors.textSecondary }]}>{intro}</Text>
      {sections.map((section) => (
        <View key={section.title} style={styles.section}>
          <Text style={[styles.heading, { color: colors.text }]}>{section.title}</Text>
          {section.paragraphs.map((paragraph) => (
            <Text key={paragraph} style={[styles.paragraph, { color: colors.textSecondary }]}>
              {paragraph}
            </Text>
          ))}
        </View>
      ))}
    </View>
  );
}

const styles = StyleSheet.create({
  updated: { fontSize: 12, marginBottom: 12 },
  section: { marginTop: 18 },
  heading: { fontSize: 15, fontWeight: "700", marginBottom: 6 },
  paragraph: { fontSize: 13, lineHeight: 20, marginBottom: 6 },
});
