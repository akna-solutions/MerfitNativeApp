import { LegalDocument } from "../../../shared/legal/LegalDocument";
import { LEGAL_UPDATED_AT, PRIVACY_INTRO, PRIVACY_SECTIONS } from "../../../shared/legal/content";
import { ProfileDetailShell } from "../../../shared/profile/components/ProfileDetailShell";

export default function PrivacyPolicyRoute() {
  return (
    <ProfileDetailShell title="Gizlilik Politikası">
      <LegalDocument updatedAt={LEGAL_UPDATED_AT} intro={PRIVACY_INTRO} sections={PRIVACY_SECTIONS} />
    </ProfileDetailShell>
  );
}
