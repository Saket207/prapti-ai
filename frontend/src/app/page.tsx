import { CampusStrip } from "@/components/home/CampusStrip";
import { Finale } from "@/components/home/Finale";
import { Hero } from "@/components/home/Hero";
import { MatchLab } from "@/components/home/MatchLab";
import { Matchsticks } from "@/components/home/Matchsticks";
import { PrivacySlider } from "@/components/home/PrivacySlider";
import { Questions } from "@/components/home/Questions";
import { Story } from "@/components/home/Story";

export default function Home() {
  return (
    <>
      <Hero />
      <Story />
      <MatchLab />
      <Matchsticks />
      <PrivacySlider />
      <CampusStrip />
      <Questions />
      <Finale />
    </>
  );
}
