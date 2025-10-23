import { Card, Avatar } from "@chakra-ui/react"
import { MyButton } from "./Button"

export const StudentCard = ({number}) => {
    return (
        <Card.Root width="320px" variant="elevated">
            <Card.Body gap="2">
                <Card.Title mt="2">Journal {number}</Card.Title>
                          <Avatar.Root>
            <Avatar.Image src="https://images.unsplash.com/photo-1511806754518-53bada35f930" />
            <Avatar.Fallback name="Nate Foss" />
          </Avatar.Root>
                    <Card.Description>
                    This is a brief description of the journal entry.
                    </Card.Description>
            </Card.Body>
      <Card.Footer justifyContent="flex-start" gap="2">
        <MyButton variant="solid" colorPalette="gray.950">View Details</MyButton>
        <MyButton variant="subtle" colorPalette="gray.950">View Feedback</MyButton>
      </Card.Footer>
    </Card.Root>
  )
}