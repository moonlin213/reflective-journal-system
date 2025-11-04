import { Stack, StackSeparator, VStack, Text, SimpleGrid } from "@chakra-ui/react"
import { NavLink } from "react-router"
import { PageLayout } from "../themes/PageLayout"
import { MyButton } from "../components/Button"
import { MyHeading } from "../components/heading"
import { JournalCard } from "../components/JournalCard"
import { WelcomeSession } from "../components/WelcomeSession"

const cards = []

for (let i = 1; i <= 10; i++) {
  cards.push(
    <JournalCard number={i}/>
  )
}

export default function Student() {
  return (
    <PageLayout>
      <Stack separator={<StackSeparator />}>
        <WelcomeSession
          title="Patient Encounter Record"
          main="Submitting your reflective journal and get feedback"
          button={<MyButton as={NavLink} to="/create" size="2xl">Create new Journal</MyButton>}
        />
        <SimpleGrid columns={3} columnGap="2" rowGap="4" my="5vh">
          {cards}
        </SimpleGrid>
      </Stack>
    </PageLayout>
)
}