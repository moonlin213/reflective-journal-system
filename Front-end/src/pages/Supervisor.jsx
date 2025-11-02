import { Heading, Text, Stack, StackSeparator, VStack, SimpleGrid } from "@chakra-ui/react"
import { PageLayout } from "../themes/PageLayout"
import { MyButton } from "../components/Button"
import { StudentCard } from "../components/StudentCard"

const cards = []

for (let i = 1; i <= 6; i++) {
  cards.push(
    <StudentCard number={i}/>
  )
}

export default function Supervisor() {
  return (
    <PageLayout>
      <Stack separator={<StackSeparator />}>
        <VStack my="10vh" gap={8}>
          <Heading color="gray.950" size="3xl">Welcome Name</Heading>
          <Text>You can give feedback on students' Journals here.</Text>
          <MyButton colorPalette="gray.950" variant="solid" size="2xl">Search Student</MyButton>
        </VStack>
          <SimpleGrid columns={3} columnGap="2" rowGap="4" my="5vh">
            {cards}
          </SimpleGrid>
      </Stack>
    </PageLayout>
  )
}