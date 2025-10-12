import { HStack } from "@chakra-ui/react"
import { MyButton } from "../components/Button"
import { FaChalkboardTeacher } from "react-icons/fa"
import { SiGoogleforms } from "react-icons/si"
import { Textarea } from "@chakra-ui/react"

export default function Home() {
  return <>
    <div>
        <HStack>
            <MyButton colorPalette="teal" variant="solid">
                <FaChalkboardTeacher /> For Supervisor
            </MyButton>
            <MyButton colorPalette="teal" variant="outline">
                <SiGoogleforms /> For Student
            </MyButton>
        </HStack>
        <Textarea variant="outline" placeholder="placeholder" />
    </div>
  </>
}