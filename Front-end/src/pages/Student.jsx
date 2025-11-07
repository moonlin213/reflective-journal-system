import { Stack, StackSeparator, VStack, Text, SimpleGrid } from "@chakra-ui/react"
import { NavLink } from "react-router-dom"
import { PageLayout } from "../themes/PageLayout"
import { MyButton } from "../components/Button"
import { MyHeading } from "../components/heading"
import { JournalCard } from "../components/JournalCard"
import { WelcomeSession } from "../components/WelcomeSession"
import { useAuth } from "../contexts/AuthContext";
import { jwtDecode } from "jwt-decode";

const cards = []

for (let i = 1; i <= 10; i++) {
  cards.push(
    <JournalCard key={i} number={i}/>
  )
}

export default function Student() {

  const token = localStorage.getItem("token");

  let decoded = {};
  if (token) {
    try {
      decoded = jwtDecode(token);
    } catch (err) {
      console.error("Invalid token", err);
    }
  }

  const userRole = decoded.role || "ABC";
  // const userName = decoded.name || "Unknown User";
  const userEmail = decoded.sub || "unknown@example.com";

  const welcomeContent =
    userRole === "student" ? (
      <WelcomeSession
        title={`Welcome back, ${userRole}!`}
        main="Submitting your reflective journal and get feedback"
        button={
          <MyButton as={NavLink} to="/create" size="2xl">
            Create new Journal
          </MyButton>
        }
      />
    ) : (
      <VStack align="start" spacing={2} p={4} borderRadius="md">
        <Text fontSize="2xl" fontWeight="bold">
          {/* Student Name: {userRole} */}
          Student Name: Name
        </Text>
        <Text fontSize="md" color="gray.600">
          {/* Student email: {userEmail} */}
          Student email: student123@abc.com
        </Text>
      </VStack>
    );

  return (
    <PageLayout>
      <Stack separator={<StackSeparator />} spacing={6}>
        {welcomeContent}
        <SimpleGrid columns={3} columnGap="2" rowGap="4" my="5vh">
          {cards}
        </SimpleGrid>
      </Stack>
    </PageLayout>
  )
}