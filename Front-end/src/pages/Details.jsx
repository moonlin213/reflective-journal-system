import { Heading, Text, Flex } from "@chakra-ui/react"
import { PageLayout } from "../themes/PageLayout"
import { MyButton } from "../components/Button"

export default function Details() {
  return (
  <PageLayout>
    <Heading color="gray.950" size="3xl">Encounter Time</Heading>
    <Text>Patient Initals</Text>
    <Text>Patient ID</Text>
    <Text>Patient Age</Text>
    <Heading color="gray.950" size="2xl">Reflective Journal</Heading>
    <Flex justify="space-between">
      <Heading color="gray.950" size="xl">Personal Reflection</Heading>
      <MyButton colorPalette="gray.950" variant="solid">Edit</MyButton>
    </Flex>
    <Text>This is my reflection...</Text>
    <Heading color="gray.950" size="xl">AI tips</Heading>
    <Text>Here are some AI-generated tips...</Text>
    <Flex justify="space-between">
      <Heading color="gray.950" size="xl">Feedback</Heading>
      <MyButton colorPalette="gray.950" variant="solid">View Feedback</MyButton>
    </Flex>
    <Text>Supervisor: </Text>
    <Text>This is the feedback...</Text>
  </PageLayout>
  )
}