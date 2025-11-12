import { NavLink } from "react-router"
import { PageLayout } from "../themes/PageLayout"
import { WelcomeSession } from "../components/WelcomeSession"
import { MyButton } from "../components/Button"
import { Stack, StackSeparator, ButtonGroup } from "@chakra-ui/react"

export default function Convenor() {
  return (
    <PageLayout>
        <Stack separator={<StackSeparator />}>
            <WelcomeSession
                title="Welcome Back!"
                main="Select to check current statistics or Manage the users."
            />
            <ButtonGroup gap={8} my={8} justify="center">
                <MyButton as={NavLink} to="/summary" size="2xl">Summary</MyButton>
                <MyButton as={NavLink} to="/user-management" variant="outline" size="2xl">User Management</MyButton>
            </ButtonGroup>
        </Stack>
    </PageLayout>
  )
}