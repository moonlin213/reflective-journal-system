import { ButtonGroup, Flex, Heading } from "@chakra-ui/react"
import { NavLink } from "react-router"
import { MyButton } from "./Button"

const linkMap = [
  { name: "Home", path: "/" },
  { name: "Create", path: "/create" },
  { name: "Details", path: "/details" },
  { name: "Summary", path: "/summary" },
  { name: "Student", path: "/student" },
  { name: "Supervisor", path: "/supervisor" },
];

export const Navbar = () => {
  return (
    <Flex as="nav" direction="row" width="100%" padding="1rem" position="absolute" top="0" left="0"
          bg="bg.emphasized" justifyContent="space-between" alignItems="center">
        <Heading as={NavLink} to="/" color="gray.950" textStyle="2xl">Reflective Journal System</Heading>
        <ButtonGroup spacing={4}>
            {linkMap.map((link) => (
                <NavLink to={link.path} >
                    {({ isActive }) => (
                        <MyButton colorPalette="gray.950" variant={isActive ? "solid" : "ghost"}>
                            {link.name}
                        </MyButton>
                    )}
                </NavLink>
            ))}
        </ButtonGroup>
    </Flex>
  )
}