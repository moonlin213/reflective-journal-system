import { Box, Container } from "@chakra-ui/react"

export const PageLayout = ({ children, maxW = "6xl", ...props }) => {
  return (
    <Box pt="80px" {...props}>
      <Container maxW={maxW} py={10}>
        {children}
      </Container>
    </Box>
  )
}