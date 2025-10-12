import { ButtonGroup, Flex, Heading } from "@chakra-ui/react"
import { MyButton } from "./Button"

export const Navbar = () => {
  return (
    <Flex as="nav" direction="row" width="100%" padding="1rem" position="fixed" top="0" left="0"
          bg="bg.emphasized" justifyContent="space-between" alignItems="center">
        <Heading color="teal" textStyle="2xl">Reflective Journal System</Heading>
        <ButtonGroup spacing={4}>
            <MyButton colorPalette="teal" variant="solid">
                Home
            </MyButton>
            <MyButton colorPalette="teal" variant="ghost">
                About
            </MyButton>
            <MyButton colorPalette="teal" variant="ghost">
                Contact
            </MyButton>
            <MyButton colorPalette="teal" variant="ghost">
                Account
            </MyButton>
        </ButtonGroup>
    </Flex>
  )
}