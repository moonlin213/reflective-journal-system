import { ButtonGroup, Flex, Heading } from "@chakra-ui/react"
import { NavLink } from "react-router"
import { MyButton } from "./Button"

const linkMap = [
  { name: "Home", path: "/" },
  { name: "Form", path: "/form" },
  { name: "Details", path: "/details" },
  { name: "Summary", path: "/summary" },
  { name: "Account", path: "/account" },
];

export const Navbar = () => {
  return (
    <Flex as="nav" direction="row" width="100%" padding="1rem" position="fixed" top="0" left="0"
          bg="bg.emphasized" justifyContent="space-between" alignItems="center">
        <Heading color="teal" textStyle="2xl">Reflective Journal System</Heading>
        <ButtonGroup spacing={4}>
            {linkMap.map((link) => (
                <NavLink to={link.path} >
                    {({ isActive }) => (
                        <MyButton colorPalette="teal" variant={isActive ? "solid" : "ghost"}>
                            {link.name}
                        </MyButton>
                    )}
                </NavLink>
            ))}
        </ButtonGroup>
    </Flex>
  )
}