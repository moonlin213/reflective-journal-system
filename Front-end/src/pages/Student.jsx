import { Stack, StackSeparator, VStack, Heading, Text, SimpleGrid } from "@chakra-ui/react"
import { NavLink } from "react-router"
import { PageLayout } from "../themes/PageLayout"
import { MyButton } from "../components/Button"
import { JournalCard } from "../components/JournalCard"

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
        <VStack my="10vh" gap={8}>
          <Heading size="3xl">Patient Encounter Record</Heading>
          <Text>Submitting your reflective journal and get feedback</Text>
          <MyButton as={NavLink} to="/create" colorPalette="gray.950" variant="solid">Create new Journal</MyButton>
        </VStack>
        <SimpleGrid columns={3} columnGap="2" rowGap="4" my="5vh">
          {cards}
        </SimpleGrid>
      </Stack>
    </PageLayout>
)
}