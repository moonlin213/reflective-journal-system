import { ButtonGroup, Flex, Heading } from "@chakra-ui/react"
import { NavLink } from "react-router"
import { MyButton } from "./Button"

export const Navbar = () => {
  return (
    <Flex as="nav" direction="row" width="100%" padding="1rem" position="fixed" top="0" left="0"
          bg="bg.emphasized" justifyContent="space-between" alignItems="center">
        <Heading color="teal" textStyle="2xl">Reflective Journal System</Heading>
        <ButtonGroup spacing={4}>
            <MyButton as={NavLink} to="/" colorPalette="teal" variant="ghost">
{/*                 <NavLink to="/" className={({ isActive }) => (isActive ? "active-link" : "")}>
                    Home
                </NavLink> */}
                Home
            </MyButton>
            <MyButton as={NavLink} to="/form" colorPalette="teal" variant="ghost">
                Form
            </MyButton>
            <MyButton as={NavLink} to="/details" colorPalette="teal" variant="ghost">
                Details
            </MyButton>
            <MyButton as={NavLink} to="/Summary" colorPalette="teal" variant="ghost">
                Summary
            </MyButton>
            <MyButton as={NavLink} to="/Account" colorPalette="teal" variant="ghost">
                Account
            </MyButton>
        </ButtonGroup>
    </Flex>
  )
}