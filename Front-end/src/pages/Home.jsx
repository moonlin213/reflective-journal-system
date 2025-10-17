import { HStack } from "@chakra-ui/react"
import { MyButton } from "../components/Button"
import { FaChalkboardTeacher } from "react-icons/fa"
import { SiGoogleforms } from "react-icons/si"
import { RiAdminLine } from "react-icons/ri";
import { PageLayout } from "../themes/PageLayout"
import { NavLink } from "react-router"

export default function Home() {
  return <>
    <PageLayout>
        <HStack align="center" justify="center" gap={5} my={5} py="30vh">
            <MyButton colorPalette="gray.950" variant="solid" size="2xl">
                <FaChalkboardTeacher /> For Supervisor
            </MyButton>
            <MyButton as={NavLink} to="/student" colorPalette="gray.950" variant="outline" size="2xl">
                <SiGoogleforms /> For Student
            </MyButton>
            <MyButton as={NavLink} to="/summary" colorPalette="gray.950" variant="ghost" size="2xl">
                <RiAdminLine /> For Convenor
            </MyButton>
        </HStack>
    </PageLayout>
  </>
}