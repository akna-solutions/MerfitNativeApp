import { LegalDocument } from "../../../shared/legal/LegalDocument";
import { LEGAL_UPDATED_AT, TERMS_INTRO, TERMS_SECTIONS } from "../../../shared/legal/content";
import { ProfileDetailShell } from "../../../shared/profile/components/ProfileDetailShell";

export default function TermsRoute() {
  return (
    <ProfileDetailShell title="Şartlar ve Koşullar">
      <LegalDocument updatedAt={LEGAL_UPDATED_AT} intro={TERMS_INTRO} sections={TERMS_SECTIONS} />
    </ProfileDetailShell>
  );
}
