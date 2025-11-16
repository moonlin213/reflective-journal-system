// Custom Button component using Chakra UI

import { Button } from "@chakra-ui/react"

export const MyButton = (props) => {
	// Default to gray solid button
	return <Button colorPalette="gray.950" variant="solid" {...props} />
}
